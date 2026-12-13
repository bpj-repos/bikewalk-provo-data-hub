"""Prepare, validate and explain a pinned all-mode traffic-warrant assessment package."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import time

from danger_zones.road_segments import encoded, digest
from danger_zones.warrant_data import checked_input, ledger, sites_and_membership, burden, reviewed_context, sha
from danger_zones.warrant_rules import evaluate, months_before
from danger_zones.warrant_validation import replay
from danger_zones.warrant_screening import study_screening
from scripts.build_catalog import checked_package, download_zip

ROOT=Path(__file__).resolve().parents[1]
DATASET='provo-traffic-warrant-assessments'
DEFINITIONS=ROOT/'data-definitions/traffic-warrants'


def read(path): return json.loads(Path(path).read_bytes())
def shard(site): return f'{int(hashlib.sha256(site.encode()).hexdigest()[:8],16)%32:02x}'


def prepare(receipt_path, output, version='1.0.0', previous=None):
    started=time.monotonic(); receipt_path=Path(receipt_path); output=Path(output)
    receipt=read(receipt_path)
    if not re.fullmatch(r'[1-9]\d*\.\d+\.\d+',version): raise ValueError('Invalid release version')
    if output.exists(): raise ValueError('Use a fresh output directory')
    end=receipt['asOfExclusive']; date.fromisoformat(end)
    if end>receipt['coverage']['throughExclusive']: raise ValueError('As-of exceeds declared source coverage')
    files={str(p):sha(p) for p in [receipt_path,*DEFINITIONS.glob('*.json'),
        ROOT/'data-definitions/crashes/road-segments-v1.json',Path(__file__),
        *sorted((ROOT/'pipelines/crashes/src/danger_zones').glob('warrant_*.py')),
        ROOT/'pipelines/crashes/src/danger_zones/road_segments.py',ROOT/'pipelines/crashes/src/danger_zones/crash_portal.py',
        ROOT/'pipelines/crashes/src/danger_zones/update_incidents.py',ROOT/'pipelines/crashes/src/danger_zones/crash_labels.py',
        *sorted((ROOT/'data-definitions/crashes').glob('*')),ROOT/'pipelines/crashes/pyproject.toml'] if p.is_file()}
    for key in ('portal','udot','roads','boundary','signals','evidence','validationEvidence'):
        if key in receipt: p=checked_input(receipt[key]); files[str(p)]=sha(p)
    fingerprint=digest({'files':sorted((Path(p).name,pin) for p,pin in files.items()),'asOfExclusive':end})
    if previous:
        old=read(Path(previous)/'datapackage.json')
        checked_package(Path(previous),{'dataset':DATASET,'version':old['version'],'sha256':sha(Path(previous)/'datapackage.json')})
        if old['dependencyFingerprint']==fingerprint: return {'status':'unchanged','path':str(previous),'sha256':sha(Path(previous)/'datapackage.json')}
    rules=read(DEFINITIONS/'rules.json'); studies=read(DEFINITIONS/'studies.json')
    validation=replay(studies['studies'])
    if validation['failures']: raise ValueError('Study replay failure: '+str(validation['failures']))
    independent=read(checked_input(receipt['validationEvidence'])) if receipt.get('validationEvidence') else None
    if independent:
        if independent['failedChecks']: raise ValueError('Resolve independent benchmark discrepancies before release')
        for key in ('portal','udot','roads'):
            if independent['sourcePins'].get(key)!=receipt[key]['sha256']: raise ValueError('Benchmark input changed: '+key)
        if independent['sourcePins'].get('benchmarks')!=sha(DEFINITIONS/'benchmarks.json'): raise ValueError('Benchmark definitions changed')
    records,crashes,coverage=ledger(receipt)
    sites,members,assignment_coverage=sites_and_membership(records,crashes,receipt,read(ROOT/'data-definitions/crashes/road-segments-v1.json'))
    by_id={c['id']:c for c in crashes}; evidence=[]
    if receipt.get('evidence'):
        reviewed=read(checked_input(receipt['evidence']))
        if reviewed['basis']!={key:receipt[key]['sha256'] for key in ('portal','udot','roads','signals')}:
            raise ValueError('Reviewed evidence basis changed; review affected evidence before reuse')
        evidence=reviewed['entries']
        site_ids={s['id'] for s in sites};rule_ids={r['id'] for r in rules['rules']}
        for e in evidence:
            if e['siteId'] not in site_ids:raise ValueError('Review references unknown site')
            if e.get('kind')=='crash-eligibility' and (e['crashId'] not in by_id or e['ruleId'] not in rule_ids):
                raise ValueError('Review references unknown crash or rule')
    studies_by_site=defaultdict(list)
    for study in studies['studies']:
        names=frozenset(study['site'].upper().split(' / '))
        matches=[s['id'] for s in sites if s['properties']['siteType']=='intersection' and names<=frozenset(s['properties']['name'].upper().split(' / '))]
        if len(matches)==1:studies_by_site[matches[0]].append(study['id'])
    shards=defaultdict(dict); membership_rows=[]; status_counts=Counter(); priority_counts=Counter()
    for site in sites:
        sid=site['id']; prop=site['properties']; rows=[]
        context,refs,eligibility=reviewed_context(evidence,sid,end)
        for m in sorted(members[sid].values(),key=lambda m:m['crashId']):
            c={**by_id[m['crashId']], 'uncertainMembership':m['uncertain'], 'eligibility':{}}
            for (cid,rule),value in eligibility.items():
                if cid==c['id']: c['eligibility'][rule]=value
            rows.append(c);membership_rows.append({'siteId':sid,**m})
        base={'site_type':prop['siteType'],'leg_count':prop['legCount'],
              'crash_coverage_complete':False,'geometry_applicable':None,**context}
        # Reported source completeness is not proof of complete site attribution.
        # A site-specific review can establish this prerequisite through evidence intake.
        # Full daily comparisons are private study evidence, outside the published schema.
        assessments=[evaluate(rule,rows,end,base,compare_periods=False) for rule in rules['rules'] if not rule['historicalOnly'] and
                     (prop['siteType'] in rule['siteTypes'] or prop['siteType']=='intersection' and bool({'approach','crossing'} & set(rule['siteTypes'])))]
        study_candidates=study_screening(rules['rules'],assessments,rows,end,prop,base)
        profile=burden(rows,end)
        supported={r['ruleId'] for r in assessments if r['componentStatus']=='met'}
        candidates={r['ruleId'] for r in assessments if any(b.get('screeningThresholdReached') for b in r['branches'])}
        tier='severe-harm-review' if profile['fatal']+profile['serious'] else 'supported-criterion-review' if supported else 'candidate-needs-evidence' if candidates else 'insufficient-evidence'
        interventions=sorted({r['intervention'] for r in rules['rules'] if r['id'] in supported|candidates and
                              not (prop['control']=='signal-roster' and r['intervention'] in ('traffic-signal','all-way-stop','minor-road-stop','yield'))})
        history=[{'asOfExclusive':months_before(end,n).isoformat(),**burden(rows,months_before(end,n).isoformat())} for n in range(60,-1,-1)]
        families={r['id']:r['evidenceFamily'] for r in rules['rules']}
        prop.update(studyInterventions=sorted({c['intervention'] for c in study_candidates}),studyCandidateCount=len(study_candidates),
                    profile=profile,priority=tier,interventions=interventions,supportedCriteria=len(supported),candidateCriteria=len(candidates),
                    supportedGrounds=len({families[k] for k in supported}),candidateGrounds=len({families[k] for k in candidates}),detailShard=shard(sid),
                    studyIds=studies_by_site.get(sid,[]))
        shards[shard(sid)][sid]={'siteId':sid,'asOfExclusive':end,'assessments':assessments,'profile':profile,'priority':tier,
                              'studyCandidates':study_candidates,'history':history,'studyIds':prop['studyIds'],'inputEvidence':refs,
                              'connectedSegmentIds':prop['segmentIds'],'coverage':receipt['coverage']}
        status_counts.update(r['status'] for r in assessments);priority_counts[tier]+=1
    # Public evidence is a strict allowlist, not a dump of source person/vehicle records.
    crash_fields=('id','date','stateId','severity','manner','modes','maneuvers','light','sourceReferences','conflicts','canonicalSiteId','assignmentStatus')
    referenced={cid for m in members.values() for cid in m}
    public_crashes=[{k:c[k] for k in crash_fields} for c in crashes if c['id'] in referenced]
    resources={'sites.geojson':{'type':'FeatureCollection','features':sites},'rules.json':rules,'studies.json':studies,
               'validation.json':validation,'membership.json':membership_rows,'crash-evidence.json':public_crashes,
               **{f'assessments-{key}.json':value for key,value in sorted(shards.items())}}
    if independent:resources['independent-validation.json']=independent
    summary={'asOfExclusive':end,'coverage':receipt['coverage'],'sources':coverage,'assignments':assignment_coverage,
             'sites':len(sites),'crashEvidenceRecords':len(public_crashes),'assessmentStatuses':dict(status_counts),
             'priorityTiers':dict(priority_counts),'ruleCount':len(rules['rules']),
             'limitations':['Comparison profiles do not establish local adoption.','Current control history and event headings/phases are incomplete.',
                            'Nearby context is possible membership, not a second canonical allocation.',
                            'No full warrant or treatment effectiveness is inferred from crash counts alone.',
                            'Historical series shows observed burden using the pinned current geography, not historical controls.']}
    resources['summary.json']=summary
    manifest={'name':DATASET,'version':version,'title':'Provo traffic warrant assessments','schemaVersion':1,'asOfExclusive':end,
              'dependencyFingerprint':fingerprint,'sourcePins':{k:v['sha256'] for k,v in receipt.items() if isinstance(v,dict) and 'sha256' in v},
              'ruleProfile':rules['profile'],'attribution':'BikeWalk Provo; Provo City; Utah Crash Data Portal; UDOT; FHWA.',
              'reuse':'Credit source agencies. Assessments are evidence screening, not agency engineering decisions.',
              'resources':[]}
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage=Path(tmp)/'package';stage.mkdir()
        for name,value in sorted(resources.items()):
            raw=encoded(value);(stage/name).write_bytes(raw)
            manifest['resources'].append({'name':name.rsplit('.',1)[0],'path':name,'bytes':len(raw),'hash':'sha256:'+hashlib.sha256(raw).hexdigest()})
        (stage/'datapackage.json').write_bytes(encoded(manifest))
        if any(sha(p)!=pin for p,pin in files.items()): raise ValueError('Input changed during preparation')
        stage.rename(output)
    verified=checked_package(output,{'dataset':DATASET,'version':version,'sha256':sha(output/'datapackage.json')})
    prefix=f'datasets/{DATASET}/{version}/'
    archive=download_zip({prefix+k:v for k,v in verified.items()},{'manifest':'/'+prefix+'datapackage.json'})
    (output.parent/(output.name+'.zip')).write_bytes(archive)
    return {'status':'prepared','path':str(output),'sha256':sha(output/'datapackage.json'),'version':version,
            'seconds':round(time.monotonic()-started,2),'summary':summary}


def register(package,pin):
    package=Path(package);m=read(package/'datapackage.json');entry={'dataset':DATASET,'version':m['version'],'sha256':pin}
    files=checked_package(package,entry)
    if read(package/'validation.json')['failures']: raise ValueError('Validation failed')
    ledger_path=ROOT/'releases/release-ledger.json';ledger_value=read(ledger_path)
    existing=[e for e in ledger_value['approved'] if (e['dataset'],e['version'])==(DATASET,m['version'])]
    if existing and existing!=[entry]: raise ValueError('Immutable pin already exists')
    if any((e['dataset'],e['version'])==(DATASET,m['version']) for e in ledger_value['withdrawn']): raise ValueError('Withdrawn version')
    target=ROOT/'releases/datasets'/DATASET/m['version']
    if target.exists(): checked_package(target,entry)
    else:
        target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            stage=Path(temp)/'package';stage.mkdir()
            for name,raw in files.items(): (stage/name).write_bytes(raw)
            stage.rename(target)
    if not existing:
        ledger_value['approved'].append(entry)
        ledger_path.write_bytes(encoded(ledger_value))
    return entry


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('prepare');a.add_argument('receipt',type=Path);a.add_argument('output',type=Path);a.add_argument('--version',default='1.0.0');a.add_argument('--previous',type=Path)
    a=sub.add_parser('validate');a.add_argument('package',nargs='?',type=Path)
    a=sub.add_parser('explain');a.add_argument('package',type=Path);a.add_argument('site')
    a=sub.add_parser('register');a.add_argument('package',type=Path);a.add_argument('sha256')
    args=p.parse_args()
    if args.command=='prepare': result=prepare(args.receipt,args.output,args.version,args.previous)
    elif args.command=='validate':
        result=replay(read(DEFINITIONS/'studies.json')['studies'])
        if args.package:
            m=read(args.package/'datapackage.json');checked_package(args.package,{'dataset':DATASET,'version':m['version'],'sha256':sha(args.package/'datapackage.json')})
        if result['failures']: raise SystemExit(json.dumps(result))
    elif args.command=='register': result=register(args.package,args.sha256)
    else: result=read(args.package/f'assessments-{shard(args.site)}.json')[args.site]
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
