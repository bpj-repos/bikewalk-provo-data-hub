"""Deterministic private candidates and exact-pin release registration."""
import csv
import fcntl
import io
import json
import re
import tempfile
from pathlib import Path
from .acquire import atomic, checked, encoded, read, sha, verify_source
from .normalize import normalize, periods
from .analysis import coverage_audit, index_outputs, validation
from .missing import complete_index
from scripts.build_catalog import checked_package, download_zip
from scripts.build_demo_counts import check_version

ROOT=Path(__file__).resolve().parents[2]
DEFINITIONS=ROOT/'data-definitions/provo-active-transportation-activity'
DATASET='provo-active-transportation-activity'


def csv_bytes(rows, fields=None):
    fields=fields or list(rows[0])
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    return stream.getvalue().encode()


def load_receipt(path):
    path=Path(path);receipt=read(path);result={}
    for key,entry in receipt['sources'].items():
        source_path=path.parent/entry['path']
        if not source_path.resolve().is_relative_to(path.parent.resolve()):raise ValueError('Unsafe source path')
        if sha(source_path.read_bytes())!=entry['sha256']:raise ValueError('Changed source receipt')
        source=read(source_path);result[key]=(verify_source(source_path.parent,source),source)
    return result


def replay(receipts,method,boundary):
    observations={};sites={};revisions=[];source_pins={}
    for receipt in receipts:
        sources=load_receipt(receipt);new_sites,new_rows=normalize(sources,method,boundary)
        for s in new_sites:
            identity=(s['site_id'],s['epoch'])
            def configuration_basis(value):
                result={k:v for k,v in value.items() if k!='notes'}
                metadata=json.loads(result['configuration']);metadata.pop('lastdata',None)
                result['configuration']=metadata
                return result
            if identity in sites and configuration_basis(sites[identity])!=configuration_basis(s):
                old=sites[identity]
                # Keep the old spatial/configuration evidence as a separate unknown-validity epoch.
                old=dict(old,epoch=old['epoch']+'-retained-'+sha(encoded(old))[:12],valid_to='',continuity_verified=False)
                sites[(old['site_id'],old['epoch'])]=old
                s=dict(s,continuity_verified=False,notes=s['notes']+'; configuration or location changed between receipts')
            sites[identity]=s
        received={r['observation_id'] for r in new_rows}
        for r in new_rows:
            oid=r['observation_id'];old=observations.get(oid)
            if old and any(old[k]!=r[k] for k in ('value','status','mode','unit','epoch')):
                revisions.append(dict(observation_id=oid,previous_value=old['value'],value=r['value'],previous_source_sha256=old['source_sha256'],source_sha256=r['source_sha256']))
            observations[oid]=r
        # Absence does not erase a prior observation, even on a full query.
        for oid,r in observations.items():
            source=sources.get(r['source'])
            start=source[1].get('windowStart') if source else None
            end=source[1].get('windowEnd') if source else None
            in_window=(not start or r['date']>=start) and (not end or r['date']<end)
            if source and in_window and oid not in received and 'absent-latest-refresh' not in r['flags']:
                r['flags']+=';absent-latest-refresh'
        for key,(_,source) in sources.items():
            source_pins[key]=sorted(set(source_pins.get(key,[]))|{e['sha256'] for e in source['entries'].values()})
    return sorted(sites.values(),key=lambda s:(s['site_id'],s['epoch'])),sorted(observations.values(),key=lambda r:r['observation_id']),revisions,source_pins


def prepare(receipts,output,version='2.0.0',previous=None,definitions=DEFINITIONS):
    output=Path(output);definitions=Path(definitions)
    if not re.fullmatch(r'[1-9]\d*\.\d+\.\d+',version):raise ValueError('Invalid semantic version')
    method=read(definitions/'method.json');registry=read(definitions/'sources.json')
    if version.split('.')[0]!=method['methodVersion'].split('.')[0]:raise ValueError('Release major must match the index method major')
    boundary_path=ROOT/method['boundary']['path'];raw=boundary_path.read_bytes()
    if sha(raw)!=method['boundary']['sha256']:raise ValueError('Boundary pin mismatch')
    sites,rows,revisions,pins=replay(receipts,method,read(boundary_path))
    if not rows:raise ValueError('No usable retained measurements')
    activity=periods(rows);index,sensitivity=index_outputs(rows,sites,method)
    index,contributions,missing_validation,holdouts,models=complete_index(index,rows,sites,method)
    checks=validation(rows,activity,sites,method);coverage=coverage_audit(rows)
    historical=[]
    for receipt in receipts:
        snapshot_sites,snapshot_rows=normalize(load_receipt(receipt),method,read(boundary_path))
        for check in validation(snapshot_rows,[],snapshot_sites,method):
            if check['test']=='dependent-pedat-query-window-comparison' and check['difference']:
                check=dict(check,test='historical-dependent-pedat-query-window-comparison')
                if check not in historical:historical.append(check)
    checks.extend(historical)
    producer={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in sorted((ROOT/'pipelines/activity').glob('*.py'))}
    producer['scripts/activity.py']=sha((ROOT/'scripts/activity.py').read_bytes())
    semantic_rows=[{k:v for k,v in r.items() if k not in ('source_sha256','source_record')} for r in rows]
    definition_pins={p.name:sha(p.read_bytes()) for p in sorted(definitions.iterdir()) if p.is_file()}
    fingerprint=sha(encoded(dict(rows=semantic_rows,sites=sites,definitions=definition_pins,producer=producer)))
    if previous:
        previous=Path(previous);m=read(previous/'datapackage.json')
        checked_package(previous,dict(dataset=DATASET,version=m['version'],sha256=sha((previous/'datapackage.json').read_bytes())))
        if m['dependencyFingerprint']==fingerprint:
            return dict(status='unchanged',path=str(previous),sha256=sha((previous/'datapackage.json').read_bytes()),version=m['version'])
    resources={
        'sites.csv':csv_bytes(sites),'observations.csv':csv_bytes(rows),'site-period-activity.csv':csv_bytes(activity),
        'index.csv':csv_bytes(index),'sensitivity.csv':csv_bytes(sensitivity),'validation.csv':csv_bytes(checks),
        'index-contributions.csv':csv_bytes(contributions),
        'missing-source-validation.csv':csv_bytes(missing_validation),
        'missing-source-holdouts.csv':csv_bytes(holdouts,['site_id','peer','method','outage_months','block_start','period','outage_position','scenario','truth','prediction','error','combined_error','half_width','covered','split']),
        'missing-source-models.json':encoded(models),
        'coverage.csv':csv_bytes(coverage),'revisions.csv':csv_bytes(revisions,['observation_id','previous_value','value','previous_source_sha256','source_sha256']),
        'method.json':encoded(method),'sources.json':encoded(registry),'boundary.geojson':raw,
        'provenance.json':encoded(dict(sourceContentPins=pins,producer=producer,privateReceiptsRequired=True,
             note='Retrieval timestamps and response headers remain in immutable private receipts, outside deterministic derived outputs.')),
        'field-dictionary.json':(definitions/'field-dictionary.json').read_bytes(),
        'usage.md':(definitions/'contract.md').read_bytes(),
        'change-notes.json':encoded(dict(version=version,scope='Validated missing-source estimates and separate uncertainty; prior candidate preserved; no consumer adoption.',
             rows=len(rows),revisions=len(revisions),headline='experimental-monitored-sites;citywide-withheld',limitations=method['citywideReadiness']['reasons']))}
    rights=[k for k in pins if registry['sources'][k]['redistribution']!='verified']
    manifest=dict(name=DATASET,version=version,title='Provo active transportation activity',schemaVersion=2,
        dependencyFingerprint=fingerprint,publicationReadiness=dict(ready=not rights,reasons=['reuse-unverified:'+k for k in rights]),
        indexReadiness=method['citywideReadiness'],reuse='Source-specific reuse review required; no blanket license applies to provider observations.',resources=[])
    for name,body in sorted(resources.items()):manifest['resources'].append(dict(name=name.rsplit('.',1)[0],path=name,bytes=len(body),hash='sha256:'+sha(body)))
    resources['datapackage.json']=encoded(manifest)
    if output.exists():
        if set(p.name for p in output.iterdir())!=set(resources) or any((output/k).read_bytes()!=v for k,v in resources.items()):
            raise ValueError('Immutable candidate differs; use a fresh output directory/version')
    else:
        output.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            stage=Path(tmp)/'package';stage.mkdir()
            for name,body in resources.items():(stage/name).write_bytes(body)
            stage.rename(output)
    pin=sha(resources['datapackage.json']);files=checked_package(output,dict(dataset=DATASET,version=version,sha256=pin))
    prefix=f'datasets/{DATASET}/{version}/'
    archive=download_zip({prefix+k:v for k,v in files.items()},dict(manifest='/'+prefix+'datapackage.json'))
    zip_path=output.parent/(output.name+'.zip')
    if zip_path.exists() and zip_path.read_bytes()!=archive:raise ValueError('Immutable ZIP differs')
    if not zip_path.exists():zip_path.write_bytes(archive)
    return dict(status='prepared',path=str(output),version=version,sha256=pin,zipSha256=sha(archive),rows=len(rows),sites=len(sites),
                sourceThrough=coverage,publicationReadiness=manifest['publicationReadiness'],indexReadiness=manifest['indexReadiness'])


def register(package,pin,approval,root=ROOT):
    """A reviewed approval file binds the exact manifest and each source's reuse decision."""
    package=Path(package);root=Path(root);m=read(package/'datapackage.json')
    if not re.fullmatch(r'[1-9]\d*\.\d+\.\d+',m['version']):raise ValueError('Invalid release version')
    entry=dict(dataset=DATASET,version=m['version'],sha256=pin);files=checked_package(package,entry)
    decision=read(approval);registry=read(package/'sources.json');provenance=read(package/'provenance.json')
    if decision.get('manifestSha256')!=pin or decision.get('dataset')!=DATASET or not decision.get('reviewer') or not decision.get('date'):
        raise ValueError('Exact manifest approval is required')
    for source in provenance['sourceContentPins']:
        permission=decision.get('sourceReuse',{}).get(source,{})
        if permission.get('approved') is not True or not permission.get('evidence'):
            raise ValueError('Missing verified reuse decision: '+source)
    ledger_path=root/'releases/release-ledger.json'
    with (root/'private/activity-register.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ledger=read(ledger_path)
        if any(e['dataset']==DATASET and e['version']==m['version'] for e in ledger['withdrawn']):raise ValueError('Withdrawn version')
        old=[e for e in ledger['approved'] if e['dataset']==DATASET and e['version']==m['version']]
        if old and old!=[entry]:raise ValueError('Immutable approved pin')
        previous=[e['version'] for e in ledger['approved'] if e['dataset']==DATASET]
        if previous and not old:
            check_version(max(previous,key=lambda v:tuple(map(int,v.split('.')))),m['version'],decision.get('change','correction'))
        target=root/'releases/datasets'/DATASET/m['version']
        if target.exists():checked_package(target,entry)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
                stage=Path(tmp)/'package';stage.mkdir()
                for name,body in files.items():(stage/name).write_bytes(body)
                stage.rename(target)
        if not old:
            ledger['approved'].append(entry);atomic(ledger_path,ledger)
    return entry
