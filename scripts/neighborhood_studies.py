"""Validate private review data and stage an immutable, owner-approved Hub package."""
import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
NAME = 'provo-neighborhood-traffic-studies'
SCHEMA = ROOT/'data-definitions/neighborhood-traffic-studies/schema.json'
INVENTORY = ROOT/'docs/research/provo-traffic-study-sources.json'
LEGACY = ROOT/'data-definitions/traffic-warrants/studies.json'


def read(path):
    return json.loads(path.read_text())


def encode(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(rows, field):
    keys = {row[field] for row in rows}
    require(len(rows) == len(keys), 'duplicate '+field)
    return keys


def validate(data):
    import jsonschema
    schema = read(SCHEMA)
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(data)
    sources = unique(data['sources'], 'sourceVersionId')
    studies = unique(data['studies'], 'studyId')
    features = data['sites']['features']
    sites = unique(features, 'id')
    reverse = {k:set() for k in sites}
    for row in data['sources']+data['studies']:
        for key in ('studyDate','presentationDate','documentDate'):
            if row.get(key) and len(row[key]) == 10:
                date.fromisoformat(row[key])
    for study in data['studies']:
        key = study['studyId']
        require(set(study['relatedStudyIds']) <= studies-{key}, 'unknown or self relation')
        selected = set(study['siteIds'])
        require(selected <= sites and (selected or study['limitations']), 'unresolved site')
        for site in selected:
            reverse[site].add(key)
        observations = unique(study['observations'], 'id')
        actions = unique(study['outcomes'], 'id')
        rows = study['observations']+study['outcomes']+study['tests']
        unique(rows, 'id')
        for row in [study]+rows+study.get('requestEvidence',[])+([study['crashRefs']] if study['crashRefs'] else []):
            require(all(c['sourceVersionId'] in sources for c in row['citations']), 'missing citation')
            if row.get('scope','study') != 'study':
                require(set(row['scope']) <= selected, 'invalid scope')
            require(set(row.get('observationIds',[])) <= observations, 'unknown measurement')
            if row.get('relatedOutcomeId'):
                require(row['relatedOutcomeId'] in actions-{row['id']}, 'invalid outcome link')
            if row.get('date') and len(row['date']) == 10:
                date.fromisoformat(row['date'])
            if row.get('status') == 'completed':
                require(row.get('stage') == 'implementation', 'unsupported completion')
    for site in features:
        require(reverse[site['id']] == set(site['properties']['studyIds']), 'inconsistent site index')


def candidate(folder):
    data = {key:read(folder/file) for key,file in [('studies','studies.json'),('sources','sources.json'),('sites','sites.geojson')]}
    validate(data)
    review = read(folder/'review.json')
    baseline = {r['id']:r['sha256'] for r in read(INVENTORY)['sources']}
    legacy = {r['id'] for r in read(LEGACY)['studies'] if r['agency']=='Provo'}
    require(set(review['legacy']) == legacy, 'unreconciled prior records')
    ids = {r['studyId'] for r in data['studies']}
    require(all(v in ids for v in review['legacy'].values()), 'missing prior study')
    log = review['documents']
    reviewed={(r['documentId'],r['sha256']) for r in log}
    require(len(reviewed)==len(log) and set(baseline.items()) <= reviewed, 'incomplete archive')
    published={(r['documentId'],r['sha256']) for r in data['sources']}
    require(published <= reviewed, 'unreviewed source version')
    linked={k for entry in log for k in entry['studyIds']}
    require(linked==ids, 'unreviewed study')
    for entry in log:
        if entry['studyIds']:
            require((entry['documentId'],entry['sha256']) in published, 'missing source version')
        require(entry['status'] in ['reviewed','duplicate','context'] and entry['reason'].strip(), 'pending review')
        require(set(entry['studyIds']) <= ids, 'unresolved study')
        if entry['status']=='reviewed':
            require(entry['studyIds'], 'missing study')
    require(not review['blockers'], 'open review issues')
    return data,review


def package(folder, version, approved=None, published=None):
    require(re.fullmatch(r'\d+\.\d+\.\d+', version), 'invalid version')
    data,review = candidate(folder)
    receipt = digest(encode([version, data, review, digest(SCHEMA.read_bytes())]))
    if not approved:
        return receipt
    require(receipt==approved, 'review changed')
    date.fromisoformat(published)
    date.fromisoformat(review['sourcesCheckedThrough'])
    root = ROOT/'releases/datasets'/NAME
    root.mkdir(exist_ok=True,parents=True)
    require(not (root/version).exists(), 'immutable version already exists')
    manifest = dict(name=NAME,version=version,schemaVersion=1,title='Provo neighborhood traffic studies',
                    publishedAt=published,sourcesCheckedThrough=review['sourcesCheckedThrough'],
                    coverage=dict(documentsReviewed=len(review['documents']),studies=len(data['studies']),
                                  unresolved=sum(not r['siteIds'] for r in data['studies'])),
                    resources=[])
    with TemporaryDirectory(dir=root) as temp:
        for key,value in data.items():
            path = key+('.geojson' if key=='sites' else '.json')
            raw = encode(value)
            (Path(temp)/path).write_bytes(raw)
            manifest['resources'].append(dict(name=key,path=path,bytes=len(raw),hash='sha256:'+digest(raw)))
        (Path(temp)/'datapackage.json').write_bytes(encode(manifest))
        Path(temp).rename(root/version)
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--version',required=True)
    parser.add_argument('--approved-sha256')
    parser.add_argument('--published')
    args=parser.parse_args()
    print(package(args.folder,args.version,args.approved_sha256,args.published))
