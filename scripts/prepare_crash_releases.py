"""Build private, aggregate-only release packages for owner review."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from scripts.build_catalog import checked_package
from scripts.restore_crash_collections import verified

AT = 'annual-at-crash-aggregates'
ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://highwaysafety.utah.gov/crash-data-and-statistics/'
REUSE = ('Credit the Utah Crash Data Portal and BikeWalk Provo when reusing these annual statistics. '
         'These terms apply to the published aggregates only.')


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode()


def prepare(manifest, digest, output, at_version, complete):
    from danger_zones.research_reports import crash_report
    managed = json.loads(verified(manifest, digest))
    snapshot = json.loads(verified(manifest.parent/'collection.json', managed['files']['collection.json']))
    fars = [(group, o) for group in snapshot['records'] for o in group['observations'] if o['sourceKey'] == 'nhtsa-fars']
    boundary = None
    extras = {}
    if fars:
        from shapely.geometry import shape
        from shapely.ops import unary_union
        from scripts.crash_road_segments import latest_boundary
        from danger_zones.fars_labels import display_rows
        boundary_path, pin = latest_boundary()
        data = json.loads(boundary_path.read_text())
        boundary = unary_union([shape(f['geometry']) for f in data['features']]) if data['type'] == 'FeatureCollection' else shape(data)
        records = {}
        for group, observation in fars:
            values = display_rows(observation)
            if values['unmapped']:
                raise ValueError('FARS labels still require review for ' + observation['id'])
            # A managed ID rooted in a restricted source is not a public join key.
            state_ids = sorted({o['sourceRecordId'] for o in group['observations'] if o['sourceKey'] in {'udot-crashes','utah-crash-portal'}})
            records[observation['sourceRecordId']] = {
                **values, 'stateCrashIds': state_ids,
                'fatalities': {k:v for k,v in group['enrichment']['fatalities'].items() if k != 'personOutcomes'},
            }
        receipt = next(source for source in managed['sources'] if source['sourceKey'] == 'nhtsa-fars')
        provenance = json.loads(verified(Path(receipt['path']), receipt['sha256']))
        extras['fars-facts.json'] = encode({'source':'NHTSA Fatality Analysis Reporting System',
                                           'archives':provenance, 'boundary':pin, 'records':records})
    report = crash_report(snapshot, complete, boundary) if fars else crash_report(snapshot, complete)
    selections = [x['filters']['Date Selection'] for x in managed['inputs']
                  if x.get('scope') == 'collection' and x.get('kind') == 'portal']
    write_package(report, selections, output, at_version, complete, extras=extras)


def city_has_recent_csv(version, years):
    return tuple(map(int, version.split('.'))) >= (1, 1, 0) and any(y < 2018 for y in years)


def recent_csv(annual):
    header, *rows = annual.splitlines(keepends=True)
    return header + b''.join(row for row in rows if int(row.split(b',', 1)[0]) >= 2018)


def write_package(report, selections, output, at_version, complete, *, city='Provo', dataset=AT, extras=None):
    output = output.resolve()
    if not output.is_relative_to(ROOT/'private') or output.exists():
        raise ValueError('Use a new directory inside private/')
    if not re.fullmatch(r'(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)', at_version):
        raise ValueError('Expected a numeric release version')
    at_years = [r['year'] for r in report['annual']]
    cols = ('year','total','bike','ped','other','complete_year')
    buf = io.StringIO(newline='')
    writer = csv.writer(buf)
    writer.writerow(cols)
    for row in report['annual']:
        modes = [row[k] for k in cols[2:5]]
        if not max(modes) <= row['total'] <= sum(modes):
            raise ValueError('Inconsistent mode totals')
        writer.writerow([row[k] for k in cols[:-1]]+[row['complete']])
    descriptions = ['Local calendar year.', f'Distinct qualifying {city} crashes.',
                    'Crashes involving a cyclist.', 'Crashes involving a pedestrian.',
                    'Crashes involving another nonmotorist conveyance.', 'Treated as a full calendar year.']
    at_files = {'annual.csv':buf.getvalue().encode(),
                'dictionary.json':encode({'primaryKey':'year','fields':[
                    dict(name=k,type='boolean' if k=='complete_year' else 'integer',description=v)
                    for k,v in zip(cols,descriptions)]}),
                'method.txt':(report['scope']+' '+report['modeMethod']+'\n').encode()}
    at_files.update(extras or {})
    if (dataset == AT and at_years and at_years[0] < 2018) or city_has_recent_csv(at_version, at_years):
        at_files['annual-from-2018.csv'] = recent_csv(at_files['annual.csv'])
        at_files['method.txt'] += (b'annual.csv includes the 2010-2017 Provo archive. Use annual-from-2018.csv to exclude that archive.\n'
                                   if dataset == AT else b'annual-from-2018.csv contains the selected years from 2018 onward.\n')
    title, version = f'{city} active transportation crashes by year', at_version
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp)/'packages'
        directory = stage/dataset/version
        directory.mkdir(parents=True)
        package = dict(name=dataset,version=version,title=title,source=SOURCE,
                       attribution='Utah Crash Data Portal. Annual statistics prepared by BikeWalk Provo.',
                       reuse=REUSE,years=at_years,completeThrough=complete,latestEvent=report['coverageEnd'],
                       coverageNote='Latest event in this selection. Full calendar year describes the reporting period. Cases can still be amended. Treat the partial year as provisional and exclude it from full-year trend comparisons.',
                       dateGuidance='https://sites.google.com/utah.gov/udot-safety-standards/training-tools-and-resources/crash-analysis-date-range-faq',
                       sourceSelection=selections,
                       citation=f'BikeWalk Provo. {title}, {version}. https://bikewalk-provo-data-hub.vercel.app/datasets/{dataset}/{version}/datapackage.json',
                       resources=[])
        if extras:
            package['attribution'] += ' FARS observations from NHTSA.'
            package['reuse'] = 'Credit NHTSA for FARS fields and the Utah Crash Data Portal, UDOT and BikeWalk Provo for the integrated aggregates.'
        for name,b in sorted(at_files.items()):
            (directory/name).write_bytes(b)
            package['resources'].append(dict(name=Path(name).stem,path=name,bytes=len(b),hash='sha256:'+hashlib.sha256(b).hexdigest()))
        raw = encode(package)
        (directory/'datapackage.json').write_bytes(raw)
        pin = hashlib.sha256(raw).hexdigest()
        checked_package(directory,dict(dataset=dataset,version=version,sha256=pin))
        print(dataset,version,pin)
        stage.rename(output)
    return output / dataset / version


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('manifest_sha')
    p.add_argument('output',type=Path)
    p.add_argument('--at-version',default='1.0.0')
    p.add_argument('--complete-through',type=int,required=True,help='Last full calendar year')
    a = p.parse_args()
    prepare(a.manifest,a.manifest_sha,a.output,a.at_version,a.complete_through)
