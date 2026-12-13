"""Read pinned all-mode evidence for the location-based mock-study playbook; never publish."""
import argparse
from calendar import monthrange
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PACKAGE = ROOT / 'releases/datasets/provo-traffic-warrant-assessments/1.1.1'


def read_package(path):
    manifest = json.loads((path / 'datapackage.json').read_text())
    wanted = {'sites.geojson', 'membership.json', 'crash-evidence.json'}
    resources = {}
    for resource in manifest['resources']:
        name = resource['path']
        if name not in wanted:
            continue
        raw = (path / name).read_bytes()
        if 'sha256:' + hashlib.sha256(raw).hexdigest() != resource['hash']:
            raise ValueError('Resource checksum mismatch: ' + name)
        resources[name] = json.loads(raw)
    if set(resources) != wanted:
        raise ValueError('Missing evidence resources')
    return manifest, resources


def subtract_months(end, months):
    ordinal = end.year * 12 + end.month - 1 - months
    year, month = divmod(ordinal, 12)
    month += 1
    return date(year, month, min(end.day, monthrange(year, month)[1]))


def summarize(rows):
    return {'crashes': len(rows), **{field: dict(sorted(Counter(str(r.get(field) or 'Unknown') for r in rows).items()))
            for field in ('manner', 'severity', 'light')},
            'withActiveTransportation': sum(bool(r['modes']) for r in rows),
            'withoutRecordedActiveTransportation': sum(not r['modes'] for r in rows)}


def extract(manifest, resources, site_ids, end):
    if end.isoformat() > manifest['asOfExclusive']:
        raise ValueError('End exceeds pinned coverage: ' + manifest['asOfExclusive'])
    sites = {f['id']: f for f in resources['sites.geojson']['features']}
    if not site_ids or set(site_ids) - set(sites):
        raise ValueError('Use an exact site ID from find')
    selected = set(site_ids)
    relations = [m for m in resources['membership.json'] if m['siteId'] in selected]
    by_id = {r['id']: r for r in resources['crash-evidence.json']}
    # One event per corridor even when several sites reference the same event.
    ids = {m['crashId'] for m in relations}
    rows = []
    for cid in sorted(ids):
        row = dict(by_id[cid])
        row['selectedMembership'] = [m for m in relations if m['crashId'] == cid]
        row['certainAssignment'] = any(not m['uncertain'] for m in row['selectedMembership']) and not row['conflicts']
        rows.append(row)
    windows = {}
    for months in (12, 36, 60):
        start = subtract_months(end, months).isoformat()
        period = [r for r in rows if start <= r['date'] < end.isoformat()]
        certain = [r for r in period if r['certainAssignment']]
        windows[str(months)] = {'start': start, 'endExclusive': end.isoformat(),
            'assigned': summarize(certain), 'possibleAdditional': summarize([r for r in period if not r['certainAssignment']])}
    return {'packageVersion': manifest['version'], 'asOfExclusive': manifest['asOfExclusive'],
        'sites': [{'type': 'Feature', 'id': s, 'geometry': sites[s]['geometry'],
            'properties': {k: v for k, v in sites[s]['properties'].items() if k in
                ('name', 'siteType', 'control', 'legCount', 'segmentIds', 'lanes',
                 'speedLimit', 'owner', 'physicalGeometryId')}} for s in sorted(selected)],
        'windows': windows,
        'evidence': [r for r in rows if subtract_months(end, 60).isoformat() <= r['date'] < end.isoformat()],
        'meaning': 'Recorded patterns, not qualifying crashes or full warrants. Membership is the pinned Hub assignment, not a reconstructed agency study boundary.'}


def review_packet(path, site_ids, end=None):
    """Private review inputs. Keep pin-era assessments distinct from current definitions."""
    from pipelines.crashes.src.danger_zones.warrant_rules import evaluate
    from scripts.mock_study_context import read_context_package, nearby_context, SCHOOL_PACKAGE
    manifest, resources = read_package(path)
    cutoff = date.fromisoformat(manifest['asOfExclusive'])
    end = end or cutoff
    union = extract(manifest, resources, site_ids, end)
    definitions = (ROOT / 'data-definitions/traffic-warrants/rules.json').read_bytes()
    rules = json.loads(definitions)
    active = [r for r in rules['rules'] if not r['historicalOnly']]
    version, digest, layers = read_context_package(SCHOOL_PACKAGE)
    hashes = {r['path']: r['hash'] for r in manifest['resources']}
    cache = {}

    def checked(name):
        if name not in cache:
            raw = (path / name).read_bytes()
            if 'sha256:' + hashlib.sha256(raw).hexdigest() != hashes[name]:
                raise ValueError('Resource checksum mismatch: ' + name)
            cache[name] = json.loads(raw)
        return cache[name]

    pinned = checked('rules.json')['rules']
    if {r['id'] for r in pinned if not r['historicalOnly']} != {r['id'] for r in active}:
        raise ValueError('Reconcile the active rule catalog with the requested pin')
    selected = {s['id'] for s in union['sites']}
    components = {}
    for site in resources['sites.geojson']['features']:
        sid = site['id']
        if sid not in selected:
            continue
        single = extract(manifest, resources, [sid], end)
        item = {'windows': single['windows'],
                'schoolContext': nearby_context(single['sites'], layers, end),
                'assigned': [r['id'] for r in single['evidence'] if r['certainAssignment']],
                'possible': [r['id'] for r in single['evidence'] if not r['certainAssignment']]}
        if site['properties']['siteType'] == 'intersection':
            rows = [dict(r, uncertainMembership=not r['certainAssignment']) for r in single['evidence']]
            context = {'site_type': 'intersection', 'leg_count': site['properties'].get('legCount')}
            item['crashWindows'] = {}
            for rule in active:
                if rule['id'] in ('all_way.A', 'minor_stop.crash', 'signal.7'):
                    assessment = evaluate(rule, rows, end.isoformat(), context)
                    item['crashWindows'][rule['id']] = {
                        'branches': assessment['details'].get('crashWindows', []),
                        'missing': assessment['missing']}
        if end == cutoff:
            shard = site['properties']['detailShard']
            if not re.fullmatch('[0-9a-f]{2}', shard):
                raise ValueError('Invalid detail shard')
            detail = checked('assessments-' + shard + '.json')[sid]
            if detail['siteId'] != sid or detail['asOfExclusive'] != end.isoformat():
                raise ValueError('Mismatched site or date')
            item['pinnedMissing'] = {a['ruleId']: a['missing'] for a in detail['assessments']}
        components[sid] = item
    return {'asOfExclusive': end.isoformat(), 'union': union, 'components': components,
            'manifestSha256': hashlib.sha256((path / 'datapackage.json').read_bytes()).hexdigest(),
            'schoolVersion': version, 'schoolManifestSha256': digest,
            'methodSha256': hashlib.sha256(definitions).hexdigest(), 'methodVersion': rules['version'],
            'sources': rules['sources'], 'currentRules': active, 'pinnedRules': pinned,
            'meaning': 'Private leads only. Component IDs span 60 months. Check window and eligibility separately. '
                       'Resolve crossing and approach scopes before comparing. Pinned missing fields are advisory.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=DEFAULT_PACKAGE)
    sub = parser.add_subparsers(dest='command', required=True)
    find = sub.add_parser('find')
    find.add_argument('terms', nargs='+', help='Case-insensitive whole-word names; all terms must match')
    find.add_argument('--type', choices=('intersection', 'segment'))
    for command in ('extract', 'review'):
        evidence = sub.add_parser(command)
        evidence.add_argument('--site', action='append', required=True)
        evidence.add_argument('--end', type=date.fromisoformat)
    args = parser.parse_args()
    if args.command == 'review':
        print(json.dumps(review_packet(args.package, args.site, args.end), indent=2))
        return
    manifest, resources = read_package(args.package)
    if args.command == 'find':
        result = [{'id': f['id'], **{k: f['properties'][k] for k in ('name', 'siteType', 'control', 'legCount')},
                   'geometry': f['geometry']} for f in resources['sites.geojson']['features']
                  if (not args.type or f['properties']['siteType'] == args.type)
                  and all(re.search(r'\b' + re.escape(t) + r'\b', f['properties']['name'], re.I) for t in args.terms)]
    else:
        result = extract(manifest, resources, args.site, args.end or date.fromisoformat(manifest['asOfExclusive']))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
