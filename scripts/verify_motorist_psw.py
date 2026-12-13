"""Exercise real PSW projections and filters in an isolated private output, never adopt."""
import argparse
import gzip
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import yaml

from danger_zones.config import DEFAULT_PRIVATE_DATA_ROOT, PACKAGE_ROOT
from danger_zones.update_incidents import read_gzip
from scripts.build_catalog import download_zip
from scripts.crash_road_segments import atomic, read, sha
from scripts.motorist_crashes import refresh
from scripts.prepare_crash_streets import build as streets, compact, digest, pinned_details
from scripts.prepare_crash_time import build as times


def archive(data, details, root):
    raw = compact(details)
    pin = digest(compact(data) + raw)
    data['dataset'] = pin
    target = root/'versions'/(pin+'.json.gz')
    target.parent.mkdir()
    target.write_bytes(gzip.compress(compact({'map': data, 'details': details}), compresslevel=3, mtime=0))
    (root/'details.json.gz').write_bytes(gzip.compress(raw, compresslevel=3, mtime=0))
    (root/'map.json').write_bytes(compact(data))
    return target


def package(directory):
    path = directory/'datapackage.json'
    manifest = read(path)
    prefix = 'datasets/' + manifest['name'] + '/' + manifest['version'] + '/'
    tree = {prefix+p.name: p.read_bytes() for p in directory.iterdir()}
    target = directory.with_suffix('.zip')
    target.write_bytes(download_zip(tree, {'manifest': '/'+prefix+'datapackage.json'}))
    return target, sha(path)


def project(group, importer):
    observations = group['observations']
    info = group['enrichment']
    fields = importer['group_classifications'](observations)
    if fields['roadUsers'] != ['Unknown']:
        raise ValueError('PSW identified a nonmotorist in the motorist population')
    context = info['context']
    stamp = observations[0]['observedAt']
    fields.update(id=group['mapId'], year=importer['local_year'](stamp), roadUsers=['Motorist'],
                  vehicleScope=info['vehicleScope'], darknessCategory=context['darkness']['category'],
                  youngChild=context['youngChild']['value'])
    point = {'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': group['mapPoint']},
             'properties': dict(fields, kind='crash', date=stamp)}
    records = importer['recorded_details'](observations)
    return point, dict(fields, records=records)


def check_year(records, root, report, importer, indexer, catalog, consumer, stress):
    features, details = [], {}
    for group in records:
        if group['mapPoint']:
            feature, detail = project(group, importer)
            features.append(feature)
            details[group['mapId']] = detail
    layer = dict(type='FeatureCollection', features=features, counts={'crash': len(features)},
                 collectionHash=report['sha256'], population='motorist-only', status='private-test')
    root.mkdir(mode=0o700)
    snapshot = archive(layer, details, root)
    pin = layer['dataset']
    index = indexer(snapshot, catalog)
    folder = root/'field-index-v1'
    folder.mkdir()
    (folder/snapshot.name).write_bytes(gzip.compress(compact(index), compresslevel=3, mtime=0))
    with tempfile.TemporaryDirectory(dir=root) as work:
        street, time = Path(work)/'street', Path(work)/'time'
        streets(snapshot, street, pin, stress['version'], stress['sha256'])
        times(snapshot, time, pin)
        subprocess.run([sys.executable, consumer/'scripts/adopt-crash-traits.py',
                        *package(street), *package(time), root], check=True, stdout=subprocess.PIPE)
        facts = read(time/'facts.json')
        for key, detail in details.items():
            if [r['recordId'] for r in detail['records']] != [f['recordId'] for f in facts[key]]:
                raise ValueError('PSW source fact mismatch')
    adopted = read(root/'map.json')
    final = adopted['dataset']
    name = final+'.json.gz'
    final_details = pinned_details(root/'versions'/name, final)
    if (details != final_details or set(details) != set(read_gzip(root/'derived-details'/name)) or
            adopted['timeHub']['crashDataset'] != pin or adopted['streetHub']['crashDataset'] != pin):
        raise ValueError('PSW companion mismatch')
    command = ['node', '--import', 'tsx', '--input-type=module', '-e',
               Path(__file__).with_suffix('.mjs').read_text(), str(root)]
    checked = subprocess.run(command, cwd=consumer, check=True, text=True, stdout=subprocess.PIPE)
    result = json.loads(checked.stdout)
    if result['records'] != len(features):
        raise ValueError('PSW projection count mismatch')
    return dict(result, dataset=final, bytes=(root/'versions'/name).stat().st_size)


def verify(consumer, output):
    consumer, output = consumer.resolve(), output.resolve()
    private = DEFAULT_PRIVATE_DATA_ROOT.resolve().parents[2]
    if not output.is_relative_to(private/'reviews') or output.exists():
        raise ValueError('Use a new private/reviews directory')
    report = refresh(verify_only=True)
    directory = Path(report['path'])
    manifest = read(directory/'manifest.json')
    at = consumer/'data/crash-stress'
    layer = read(at/'map.json')
    raw = gzip.decompress((at/'details.json.gz').read_bytes())
    details = json.loads(raw)
    pin = layer.pop('dataset')
    if digest(compact(layer)+raw) != pin or layer['collectionHash'] != report['atCollection']:
        raise ValueError('PSW must use the paired AT collection')
    refs = {f['properties']['id'] for f in layer['features'] if f['properties']['kind'] == 'crash'}
    if refs != set(details):
        raise ValueError('Invalid AT details')
    state = {str(r['recordId']) for d in details.values() for r in d['records']
             if r['source'] in {'UDOT', 'Utah Crash Data Portal'}}
    sys.path.insert(0, str(consumer/'scripts'))
    importer = runpy.run_path(str(consumer/'scripts/import-crash-stress.py'))
    indexer = runpy.run_path(str(consumer/'scripts/build-crash-field-index.py'))['build']
    catalog = yaml.safe_load((PACKAGE_ROOT/'catalog/incident-metadata/fields.yml').read_text())
    years = {}
    output.mkdir(mode=0o700, parents=True)
    for source in sorted(directory.glob('records-*.json.gz')):
        rows = read_gzip(source)
        year = source.name[8:12]
        for group in rows:
            key = group['observations'][0]['sourceRecordId']
            if key in state or group['mapId'] in refs:
                raise ValueError('PSW duplicate crash')
            state.add(key)
            refs.add(group['mapId'])
        years[year] = check_year(rows, output/year, report, importer, indexer, catalog, consumer,
                                 manifest['dependencies']['stress'])
        print(year, years[year]['records'], file=sys.stderr, flush=True)
    if (sum(y['records'] for y in years.values()) != report['totals']['mapped'] or
            sum(y['carsOnly'] for y in years.values()) != report['totals']['mappedCarsOnly']):
        raise ValueError('Incomplete PSW projection')
    if report != refresh(verify_only=True) or read(at/'map.json')['dataset'] != pin:
        raise ValueError('Paired inputs changed during test')
    result = dict(atPin=pin, atCount=len(details), motorist=report, years=years,
                  status='private-adapter-tested', reviewedBriefs=False)
    atomic(output/'verification.json', result)
    return result


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('consumer', type=Path)
    parser.add_argument('output', type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
