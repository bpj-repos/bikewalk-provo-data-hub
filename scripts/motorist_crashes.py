"""Build or verify the separate, private motorist-only collection from accepted receipts."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
import os
from pathlib import Path
import tempfile

from shapely.geometry import Point, shape
from shapely.prepared import prep

from danger_zones.config import DEFAULT_PRIVATE_DATA_ROOT, HUB_ROOT
from danger_zones.crash_portal import read_portal
from danger_zones.motorist_crashes import (
    at_evidence, check_disjoint, public_id, restore_factors, select,
)
from danger_zones.road_segments import assign, crash_records, digest, encoded
from danger_zones.update_incidents import (
    POLICY, portal_parser_hash, read_gzip, tool_hash, udot_observations, update_lock,
)
from scripts.crash_road_segments import RULES, atomic, latest_boundary, latest_package, read, sha

DATASET = 'provo-motorist-only-crashes'
FILTERS = {'Age Range': 'All Ages Included', 'Agency': 'All', 'Counties': 'All', 'City': 'Provo',
           'Days': 'Mon, Tue, Wed, Thu, Fri, Sat, Sun', 'Hours': '12:00 AM to 11:59 PM',
           'Months': 'All Months', 'Number of Vehicles': 'All Vehicle Counts Included',
           'Vehicle Types': 'All'}


def checked(path, expected):
    if sha(path) != expected:
        raise ValueError('Motorist input checksum mismatch: ' + Path(path).name)
    return Path(path)


def city_rows(root, inputs):
    rows, receipts = {}, []
    parser = portal_parser_hash()
    for source in inputs:
        if source.get('kind') != 'portal' or source.get('scope') != 'collection':
            continue
        pin = source['sha256']
        directory = root/'incident-inputs'/pin
        book = checked(directory/'records.xlsx', pin)
        cache = directory/f'portal-{parser}.json.gz'
        receipt = cache.with_suffix('.receipt.json')
        if cache.exists() and receipt.exists():
            evidence = read(receipt)
            if evidence['parserSha256'] != parser:
                raise ValueError('Stale Portal parser')
            payload = read_gzip(checked(cache, evidence['sha256']))
            records, filters = payload['records'], payload['filters']
        else:
            records, filters = read_portal(book, include_all=True, validate=True)
        if filters != source['filters'] or any(filters.get(k) != v for k, v in FILTERS.items()):
            raise ValueError('Unexpected city filter')
        if not records or len({o['sourceRecordId'] for o in records}) != len(records):
            raise ValueError('Empty or duplicate Portal delivery')
        for o in records:
            key = o['sourceRecordId']
            if o.get('sourceSnapshotId', pin) != pin or not key.isdecimal():
                raise ValueError('Invalid source receipt or state ID')
            if o['metadata']['crash']['City_Geo'] != 'Provo':
                rows.pop(key, None)
                continue
            o['sourceSnapshotId'] = pin
            rows[key] = restore_factors(o, rows.get(key))
        receipts.append({'sha256': pin, 'selection': filters['Date Selection'], 'count': len(records)})
    if not rows:
        raise ValueError('No city Portal records')
    return rows, receipts


def sources(root):
    pointer = read(root/'datastores/combined-incidents.json')
    ref = pointer['releaseManifest']
    manifest = read(checked(ref['path'], ref['sha256']))
    if manifest['files']['collection.json'] != pointer['sha256'] or manifest['releaseId'] != pointer['snapshotId']:
        raise ValueError('AT collection/manifest mismatch')
    checked(pointer['path'], pointer['sha256'])
    udot, = [item for item in manifest['sources'] if item['sourceKey'] == 'udot-crashes']
    checked(udot['path'], udot['sha256'])
    roads = read(root.parent/'road-segments/source.json')
    for part in ('road', 'metadata'):
        checked(roads[part]['path'], roads[part]['sha256'])
    boundary, stress = latest_boundary()
    sites, intersections = latest_package('provo-intersections')
    dependencies = dict(atCollection=pointer['sha256'], atManifest=ref['sha256'], udot=udot['sha256'],
                        roads=roads['road']['sha256'], roadMetadata=roads['metadata']['sha256'],
                        stress=stress, intersections=intersections, pipeline=tool_hash(),
                        tools={str(p.relative_to(HUB_ROOT)): sha(p) for p in [
                            Path(__file__), RULES, POLICY, HUB_ROOT/'scripts/prepare_crash_streets.py',
                            HUB_ROOT/'scripts/crash_road_segments.py',
                            *[HUB_ROOT/'pipelines/crashes/src/danger_zones'/name for name in
                              ('motorist_crashes.py', 'motor_vehicle_candidate.py', 'road_segments.py')]]})
    return dependencies, pointer, manifest, udot, roads, boundary, sites


def population(root, inputs):
    deps, pointer, manifest, source, roads, boundary, sites = inputs
    collection = read(pointer['path'])
    portal, receipts = city_rows(root, manifest['inputs'])
    observations = udot_observations(Path(source['path']))
    lookup = {o['sourceRecordId']: o for o in observations}
    if len(lookup) != len(observations):
        raise ValueError('Duplicate UDOT identity')
    groups, decisions, leads = select(portal, lookup, collection, read(POLICY))
    return groups, decisions, leads, receipts, lookup.keys() - portal.keys()


def locations(groups, inputs):
    deps, _, _, _, roads, boundary, sites = inputs
    polygon = read(boundary)['features'][0]['geometry']
    if roads['source']['query']['geometry'] != ','.join(map(str, shape(polygon).bounds)):
        raise ValueError('City road capture scope changed')
    features = read(roads['road']['path'])['features']
    rules = read(RULES)
    fields = {field['name'] for field in read(roads['metadata']['path'])['fields']}
    if fields != set(rules['reviewedSourceFields']) or any(set(f['properties']) - fields for f in features):
        raise ValueError('Unreviewed City road schema')
    if len(features) < rules['minimumSourceSegments']:
        raise ValueError('Incomplete road inventory')
    result = assign({'records': list(groups.values())}, features, polygon, rules,
                    deps['roads'], read(sites/'sites.geojson')['features'])
    return {r['crashId'][6:]: r['roadLocation'] for r in crash_records(result)}, result['coverage.json']


def write_years(stage, groups, decisions, roads, boundary):
    from danger_zones.common_structure import read_contract
    from danger_zones.crash_context import load_register
    from danger_zones.derived_incidents import read_rules
    from danger_zones.field_inventory import read_catalog
    from danger_zones.motorist_crashes import enrich

    catalog = read_catalog()
    contract, rules, register = read_contract(catalog=catalog), read_rules(), load_register()
    city = prep(shape(read(boundary)['features'][0]['geometry']))
    years = defaultdict(list)
    totals = defaultdict(Counter)
    issues = Counter()
    for key, item in decisions.items():
        totals[item['year']][item['status']] += 1
        if item['status'] == 'included':
            years[item['year']].append(key)
    if len(roads) != len(groups):
        raise ValueError('Road coverage mismatch')
    for year in sorted(totals):
        rows = []
        for key in sorted(years[year]):
            group = groups.pop(key)
            enrich(group, catalog, contract, rules, register)
            group['mapId'] = public_id(key)
            enrichment = group['enrichment']
            enrichment['roadLocation'] = roads.pop(group['mapId'])
            for observation in enrichment['observations']:
                issues.update(observation['issues'])
            point = next((o['coordinates'] for o in group['observations']
                          if o.get('coordinates') and city.covers(Point(o['coordinates']))), None)
            group['mapPoint'] = [round(v, 4) for v in point] if point else None
            cars = enrichment['vehicleScope'] == 'only'
            totals[year]['carsOnly'] += cars
            totals[year]['mapped'] += bool(point)
            totals[year]['mappedCarsOnly'] += bool(point) and cars
            totals[year]['retainedFactors'] += 'rollupsFrom' in group['observations'][0]
            rows.append(group)
        (stage/f'records-{year}.json.gz').write_bytes(gzip.compress(encoded(rows), compresslevel=4, mtime=0))
    if groups or roads:
        raise ValueError('Unaccounted motorist records')
    columns = ['included', 'mapped', 'carsOnly', 'mappedCarsOnly', 'excluded', 'unresolved', 'retainedFactors']
    with (stage/'annual.csv').open('w', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['year', *columns])
        for year, counts in sorted(totals.items()):
            writer.writerow([year, *(counts[k] for k in columns)])
    return {k: sum(counts[k] for counts in totals.values()) for k in columns}, issues


def build(root, inputs, stage):
    deps, pointer, _, _, _, boundary, _ = inputs
    groups, decisions, leads, receipts, extra = population(root, inputs)
    if not groups:
        raise ValueError('Empty motorist population requires review')
    roads, coverage = locations(groups, inputs)
    totals, issues = write_years(stage, groups, decisions, roads, boundary)
    review = {'decisions': decisions, 'policeLeads': leads, 'udotWithoutCityRoster': sorted(extra)}
    (stage/'review.json.gz').write_bytes(gzip.compress(encoded(review), mtime=0))
    resources = {p.name: sha(p) for p in sorted(stage.iterdir())}
    manifest = dict(dataset=DATASET, schemaVersion=1, status='private-candidate',
                    atRelease=pointer['snapshotId'], dependencies=deps, receipts=receipts,
                    totals=totals, reasons=Counter(r['reason'] for r in decisions.values()),
                    derivationIssues=issues, roadCoverage=coverage, resources=resources)
    atomic(stage/'manifest.json', manifest)


def verify(directory, inputs, pin):
    deps, pointer, *_ = inputs
    manifest = read(checked(directory/'manifest.json', pin))
    if manifest['dependencies'] != deps or manifest['dataset'] != DATASET:
        raise ValueError('Motorist release is stale or incompatible')
    for name, expected in manifest['resources'].items():
        checked(directory/name, expected)
    decisions = read_gzip(directory/'review.json.gz')['decisions']
    included = {k for k, v in decisions.items() if v['status'] == 'included'}
    at, _, _ = at_evidence(read(pointer['path']))
    seen, mapped, refs = set(), set(), set()
    for path in sorted(directory.glob('records-*.json.gz')):
        batch = {}
        for group in read_gzip(path):
            key = group['observations'][0]['sourceRecordId']
            if (key in seen or group['mapId'] in refs or group['mapId'] != public_id(key)
                    or path.name != f"records-{decisions[key]['year']}.json.gz"):
                raise ValueError('Duplicate or incorrect motorist record')
            seen.add(key)
            refs.add(group['mapId'])
            if group['mapPoint']:
                mapped.add(key)
            batch[key] = group
        check_disjoint(batch, at)
    if (seen != included or len(mapped) != manifest['totals']['mapped'] or
            len(seen) != manifest['totals']['included'] or len(decisions) != sum(
                manifest['totals'][s] for s in ('included', 'excluded', 'unresolved'))):
        raise ValueError('Motorist coverage mismatch')
    return {'path': str(directory), 'sha256': pin, 'atCollection': deps['atCollection'],
            'sharedStateIds': len(seen & at), 'totals': manifest['totals']}


def refresh(root=DEFAULT_PRIVATE_DATA_ROOT, *, verify_only=False, expected=None):
    root = Path(root)
    target = root.parent/'motorist-only'
    with update_lock(root):
        inputs = sources(root)
        deps = inputs[0]
        if expected is not None and expected != deps['atCollection']:
            raise ValueError('AT collection advanced during motorist refresh')
        directory = target/'releases'/digest(deps)
        current = target/'current.json'
        prior = read(current) if current.exists() else {}
        if verify_only and prior.get('release') != directory.name:
            raise ValueError('Motorist-only pointer is missing or stale')
        if not directory.exists():
            if verify_only or prior.get('release') == directory.name:
                raise ValueError('Missing motorist release')
            directory.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=directory.parent) as temp:
                stage = Path(temp)/'candidate'
                stage.mkdir(mode=0o700)
                build(root, inputs, stage)
                verify(stage, inputs, sha(stage/'manifest.json'))
                stage.rename(directory)
        pin = prior['sha256'] if prior.get('release') == directory.name else sha(directory/'manifest.json')
        report = verify(directory, inputs, pin)
        if sources(root)[0] != deps:
            raise ValueError('Motorist dependencies changed during verification')
        new = {'release': directory.name, 'sha256': pin, 'atCollection': deps['atCollection']}
        if prior != new:
            if verify_only:
                raise ValueError('Invalid motorist pointer')
            atomic(current, new)
        return dict(report, status='verified' if verify_only else 'unchanged' if prior == new else 'prepared')


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    print(json.dumps(refresh(**vars(parser.parse_args())), indent=2))
