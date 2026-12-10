"""Read pinned all-mode evidence for the count-free mock-study playbook; never publish."""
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=DEFAULT_PACKAGE)
    sub = parser.add_subparsers(dest='command', required=True)
    find = sub.add_parser('find')
    find.add_argument('terms', nargs='+', help='Case-insensitive whole-word names; all terms must match')
    find.add_argument('--type', choices=('intersection', 'segment'))
    evidence = sub.add_parser('extract')
    evidence.add_argument('--site', action='append', required=True)
    evidence.add_argument('--end', type=date.fromisoformat)
    args = parser.parse_args()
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
