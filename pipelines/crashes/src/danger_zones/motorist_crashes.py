"""Private Provo motorist population. Never infer participation by subtracting AT."""
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json

from pyproj import Geod

from .crash_portal import state_join_evidence, ZONE
from .incident_updates import candidate_rows, local_rows
from .match_review import review
from .motor_vehicle_candidate import classify

STATE = {'utah-crash-portal', 'udot-crashes'}
BODIES = {
    'Passenger Car', 'Passenger Car (4 door) (legacy code)', 'Station Wagon (legacy code)',
    'Sport Utility Vehicle', 'Pickup', 'Van or Mini Van (legacy code)', 'Passenger Van (<9 seats)',
    'Cargo Van', 'Passenger Van (9-12 seats)', 'Passenger Van (15 seats)', 'Single Unit Truck',
    'Single Unit Truck (3 or more axles) (legacy code)', 'Truck Tractor', 'Heavy Truck Other',
}
GEOD = Geod(ellps='WGS84')


def vehicle_scope(vehicles):
    cars = [v.get('vehicleBodyType_label') in BODIES for v in vehicles]
    return 'only' if cars and all(cars) else 'some' if any(cars) else 'none'


def public_id(key):
    return hashlib.sha256(('motorist-state:' + key).encode()).hexdigest()[:24]


def roster(rows):
    return Counter(json.dumps(r, sort_keys=True, default=str) for r in rows)


def restore_factors(current, prior):
    """Carry a whole omitted section only across identical source evidence."""
    m = current['metadata']
    if m['rollups'] or not prior:
        return current
    old = prior['metadata']
    if (not old['rollups'] or any(current[k] != prior[k] for k in
            ('sourceRecordId', 'observedAt', 'timePrecision', 'coordinates')) or
            m['crash'] != old['crash'] or any(roster(m[k]) != roster(old[k]) for k in ('vehicles', 'persons'))):
        return current
    return {**current, 'metadata': {**m, 'rollups': old['rollups']},
            'rollupsFrom': prior.get('rollupsFrom', prior['sourceSnapshotId'])}


def at_evidence(collection):
    ids, clocks, police = set(), defaultdict(list), []
    for group in collection['records']:
        observations = group['observations']
        expanded = [r for o in observations for r in (o, o.get('statePortal')) if r]
        state = [r for r in expanded if r['sourceKey'] in STATE]
        ids.update(str(o['sourceRecordId']) for o in state)
        link = group.get('reviewedLink')
        if link:
            ids.add(link['udotId'].split(':', 1)[1])
        if not state:
            police.extend(local_rows(observations))
        for o in expanded:
            if o['sourceKey'] == 'provo-police-incidents':
                continue
            if o.get('coordinates') and o.get('observedAt'):
                clocks[local_minute(o)].append(o['coordinates'])
    return ids, clocks, police


def local_minute(o):
    stamp = datetime.fromisoformat(o['observedAt'].replace('Z', '+00:00'))
    return stamp.replace(tzinfo=stamp.tzinfo or ZONE).astimezone(ZONE).isoformat(timespec='minutes')


def select(portal, udot, collection, policy):
    ids, clocks, police = at_evidence(collection)
    groups, decisions = {}, {}
    for key, row in portal.items():
        other = udot.get(key)
        status, reason = classify(row['metadata'])
        if key in ids:
            status, reason = 'excluded', 'managed AT identity'
        elif row.get('modes') or (other and other.get('modes')):
            status, reason = 'excluded', 'nonmotorist evidence'
        elif status == 'included':
            if other and not state_join_evidence(other, row):
                status, reason = 'unresolved', 'state identity conflict'
            elif any(GEOD.inv(*o['coordinates'], *point)[2] <= 100
                     for o in (row, other) if o for point in clocks.get(local_minute(o), [])):
                status, reason = 'unresolved', 'nearby AT event in same minute'
        decisions[key] = {'status': status, 'reason': reason, 'year': int(row['observedAt'][:4])}
        if status == 'included':
            groups[key] = {'id': 'motorist-state:' + key, 'observations': [row] + ([other] if other else [])}
    # Even contradictory leads are withheld. A police report time is not a crash clock.
    leads = defaultdict(list)
    if police and groups:
        rows = candidate_rows({'portal': {portal[k]['id']: portal[k] for k in groups}, 'observations': {}})
        for match in review(police, rows, policy):
            for lead in match['candidates']:
                key = lead['stateId']
                leads[key].append({'policeId': match['police']['id'], 'tier': lead['tier']})
                decisions[key].update(status='unresolved', reason='police-only AT lead')
                groups.pop(key, None)
    check_disjoint(groups, ids)
    return groups, decisions, leads


def check_disjoint(groups, at_ids):
    seen = set()
    for key, group in groups.items():
        if key in at_ids or public_id(key) in seen or not group['observations']:
            raise ValueError('AT overlap or repeated motorist identity')
        seen.add(public_id(key))
        sources = set()
        for o in group['observations']:
            if (o['sourceKey'] not in STATE or o['sourceKey'] in sources or o.get('modes')
                    or str(o['sourceRecordId']) != key or o.get('statePortal')):
                raise ValueError('Ambiguous motorist source membership')
            sources.add(o['sourceKey'])
        if 'utah-crash-portal' not in sources:
            raise ValueError('Missing Portal roster')


def enrich(group, catalog, contract, rules, register):
    """Use the same normalized facts and context rules, excluding AT-only measures."""
    from .crash_context import reported_darkness, school_context
    from .crash_enrichment import normalized_rows
    from .derived_incidents import derive, merge_person_results

    facts, children = [], []
    sources = {o['id']: o for o in group['observations']}
    for o in sources.values():
        # The motorist workbook also contains a negative calculated age (-1).
        # Keep the source intact and withhold that age from derived measures.
        projection = o
        issues = []
        if o['sourceKey'] == 'utah-crash-portal':
            people = []
            for person in o['metadata']['persons']:
                if str(person.get('ageCalculated')) == '-1':
                    person = {**person, 'ageCalculated': None}
                    issues.append('person.age:negative-source-value')
                people.append(person)
            projection = {**o, 'metadata': {**o['metadata'], 'persons': people}}
        rows = normalized_rows(projection, catalog, contract)
        result = derive(rows[0], rows, rules)
        derived = result['derived']
        children.append({'observationId': o['id'], **derived['young_child']})
        names = ('time', 'lighting_group', 'weather', 'road_surface', 'reported_behavior_flags',
                 'reported_driver_circumstances', 'vehicle_movements_present')
        fields = {('lighting' if k == 'lighting_group' else k): derived[k] for k in names}
        facts.append({'observationId': o['id'], 'fields': fields, 'issues': issues + result['issues']})
    first = group['observations'][0]['metadata']
    outcomes = {}
    for role in ('Driver', 'Passenger'):
        people = [p for p in first['persons'] if p['personType_label'] == role]
        outcomes[role] = dict(Counter(p.get('injuryLevel_label') or 'Unknown' for p in people))
    group['enrichment'] = {
        'observations': facts, 'occupantInjuries': outcomes,
        'vehicleScope': vehicle_scope(first['vehicles']),
        'context': {'schemaVersion': 1, 'darkness': reported_darkness(facts),
                    'youngChild': {**merge_person_results(children), 'maximumAgeYears': 12},
                    'school': school_context(group, facts, sources, register)}}
