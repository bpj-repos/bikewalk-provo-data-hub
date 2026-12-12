"""Attach FARS evidence to managed crash groups using source-qualified identities."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from pyproj import Geod
from shapely.geometry import Point

from .fars import SOURCE
from .util import sha256_json

LOCAL = ZoneInfo('America/Denver')
GEOD = Geod(ellps='WGS84')
RULE = 'local-minute-coordinate-mode-v1'


def local_time(observation):
    value = datetime.fromisoformat(observation['observedAt'])
    return value.astimezone(LOCAL).replace(tzinfo=None) if value.tzinfo else value


def mode_set(observation):
    if observation.get('modes'):
        return set(observation['modes'])
    return {
        'bicycle': {'bicycle'}, 'electric-bicycle': {'bicycle'},
        'pedestrian': {'pedestrian'}, 'pedestrian-and-scooter': {'pedestrian', 'other-micromobility'},
    }.get(observation.get('mode'), set())


def group_rows(group):
    for item in group['observations']:
        if item['sourceKey'] != SOURCE:
            yield item
            if item.get('statePortal'):
                yield item['statePortal']


def candidates_for(observation, by_day):
    when = local_time(observation)
    candidates = {}
    for offset in (-1, 0, 1):
        for group_id, other in by_day[when.date() + timedelta(days=offset)]:
            shared_modes = mode_set(observation) & mode_set(other)
            then = local_time(other)
            clocks = observation['timePrecision'] != 'date' and other.get('timePrecision') != 'date' and len(other['observedAt']) > 10
            distance = None
            if observation['coordinates'] is not None and other['coordinates'] is not None:
                distance = GEOD.inv(*observation['coordinates'], *other['coordinates'])[2]
            minutes = abs((when - then).total_seconds()) / 60 if clocks else None
            near_clock = minutes is not None and min(minutes, abs(minutes - 1440)) <= 2
            if minutes is not None and minutes > 90 and not near_clock:
                continue
            if distance is not None and distance > (1000 if near_clock else 500):
                continue
            if not shared_modes and not (near_clock and distance is not None and distance <= 100):
                continue
            if distance is None and (minutes is None or minutes > 5) and then.date() != when.date():
                continue
            # Police workbooks give report times. Use these as review leads only.
            clear = (bool(shared_modes) and other['sourceKey'] != 'provo-police-incidents' and minutes is not None
                     and minutes <= 1 and distance is not None and distance <= 30)
            candidates.setdefault(group_id, []).append({
                'observationId': other['id'], 'distanceMeters': round(distance, 1) if distance is not None else None,
                'minutesApart': round(minutes, 2) if minutes is not None else None,
                'sharedModes': sorted(shared_modes), 'clear': clear,
            })
    return [{'groupId': k, 'evidence': v} for k, v in sorted(candidates.items())]


def compare(groups, observations):
    by_day = defaultdict(list)
    for group in groups:
        for row in group_rows(group):
            by_day[local_time(row).date()].append((group['id'], row))
    reports = {}
    claims = Counter()
    for key, observation in sorted(observations.items()):
        candidates = candidates_for(observation, by_day)
        clear = (len(candidates) == 1 and any(e['clear'] for e in candidates[0]['evidence']))
        target = candidates[0]['groupId'] if clear else None
        claims.update(c['groupId'] for c in candidates)
        reports[key] = {'candidates': candidates, 'target': target,
                        'status': 'candidate' if candidates else 'unmatched'}
    for report in reports.values():
        if report['target'] and claims[report['target']] != 1:
            report['target'] = None
    return reports


def is_located_in_provo(observation, boundary):
    point = observation.get('coordinates')
    return point is not None and boundary.covers(Point(*point))


def reconcile(combined, old, state):
    """Apply approved attachments and retain prior admissions across rebuilds."""
    observations = state.get('fars', {})
    if not observations:
        return {}
    from scripts.crash_road_segments import load_provo_boundary
    boundary, _ = load_provo_boundary()
    local_observations = {key: row for key, row in observations.items() if is_located_in_provo(row, boundary)}
    groups = {g['id']: g for g in combined['records']}
    anchors = {row['id']: g for g in groups.values() for row in group_rows(g)}
    reports = compare(groups.values(), local_observations)
    previous = {o['id']: (g, o) for g in old['records'] for o in g['observations'] if o['sourceKey'] == SOURCE}
    used = set()
    for key in sorted(observations):
        row = observations[key]
        basis = sha256_json(row)
        if key not in local_observations:
            reports[key] = {'candidates': [], 'target': None, 'basis': basis,
                            'status': 'unlocated' if row['coordinates'] is None else 'outside-provo'}
            continue
        report = reports[key]
        report['basis'] = basis
        manual = state.get('farsDecisions', {}).get(key)
        if manual and manual['basis'] != basis:
            report['status'] = 'changed-since-review'
            manual = None
        prior, prior_row = previous.get(key, (None, None))
        prior_target = next((anchors[o['id']] for o in group_rows(prior) if o['id'] in anchors), None) if prior else None
        target = None
        if manual and manual['action'] == 'match':
            target = groups.get(manual['groupId']) or anchors.get(manual['groupId'])
            if target is None:
                report['status'] = 'target-identity-changed'
        elif manual and manual['action'] == 'admit':
            target = prior_target
            if target is None and report['target']:
                target = groups[report['target']]
            if target is None:
                target = {'id': key, 'observations': []}
                groups[key] = target
            elif target['id'] != key:
                groups.pop(target['id'])
                target['id'] = key
                groups[key] = target
        elif (not manual and key not in state.get('farsMissing', ())
              and state.get('farsAutoMatch') == RULE and report['target']
              and (not prior or (prior_target and prior_target['id'] == report['target']))):
            target = groups.get(report['target'])
        if not target and prior and (not manual or manual['action'] != 'reject'):
            # Preserve the last approved evidence while the changed linkage is reviewed.
            target = prior_target
            if target is None and prior['id'] == key:
                target = {'id': key, 'observations': []}
                groups[key] = target
            if target is None:
                raise ValueError('Previously accepted FARS match lost its managed group: ' + key)
            row = prior_row
            report['status'] = 'retained-for-review'
        elif target:
            report['status'] = 'reviewed' if manual else 'automatic'
        elif manual:
            report['status'] = 'rejected'
        if target:
            if target['id'] in used:
                raise ValueError('Two FARS cases target one managed crash: ' + target['id'])
            used.add(target['id'])
            target['observations'].append(row)
            target['farsMatch'] = {'observationId': key, 'status': report['status'],
                                   'rule': RULE, 'candidates': report['candidates']}
            if manual:
                target['farsMatch']['decision'] = manual
            report['acceptedGroupId'] = target['id']
    combined['records'] = sorted(groups.values(), key=lambda g: g['id'])
    combined['counts']['records'] = len(groups)
    combined['counts']['sourceObservations'] += len(used)
    return reports
