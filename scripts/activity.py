"""Update, replay, inspect and register the distinct active transportation activity dataset."""
import argparse
from datetime import date,datetime,timedelta,timezone
import fcntl
import json
import os
from pathlib import Path
import sys
from pipelines.activity.acquire import arcgis,atomic,encoded,immutable,import_snapshot,read,request,sha,verify_source
from pipelines.activity.package import DATASET,DEFINITIONS,ROOT,prepare,register
from scripts.build_catalog import checked_package


def capture(root,selected,start,end,registry):
    sources={}
    for key in selected:
        definition=dict(registry['sources'][key]);directory=root/key
        if definition['kind']=='arcgis':
            if key=='counter-observations' and start:
                d=date.fromisoformat(start)
                definition['where']+=f' AND (year > {d.year} OR (year = {d.year} AND month >= {d.month}))'
            receipt=arcgis(directory,definition)
            receipt['windowStart']=start if key=='counter-observations' else None
        elif definition['kind']=='roster':
            data,entry=request(directory,'roster',definition['endpoint'],definition['parameters'])
            if data.get('@odata.nextLink') or data.get('@odata.count')!=len(data.get('value',[])):
                raise ValueError('Incomplete signal roster')
            receipt=dict(kind='reports',entries={'roster':entry},complete=True)
        else:
            entries={};begin=date.fromisoformat(start or '2026-01-01');finish=date.fromisoformat(end)
            if begin>=finish:raise ValueError('Signal start must precede exclusive end')
            # Bounded monthly daily-estimate requests; retain exact window-dependent model outputs.
            cursor=begin
            while cursor<finish:
                following=min((cursor.replace(day=28)+timedelta(days=4)).replace(day=1),finish)
                params=dict(locationIdentifiers=definition['locationIdentifiers'],startDate=str(cursor)+'T00:00:00',endDate=str(following)+'T00:00:00',timeUnit=1)
                key_name='PedestrianAggregation-'+str(cursor)
                data,entries[key_name]=request(directory,key_name,definition['endpoint']+'PedestrianAggregation/getReportData',params,True)
                if not isinstance(data,list) or {str(x['locationIdentifier']) for x in data}!=set(definition['locationIdentifiers']):
                    raise ValueError('Incomplete requested signal membership')
                cursor=following
            # One explicit short controller window per site, kept apart from daily modeled series.
            sample=finish-timedelta(days=1)
            for pid in definition['locationIdentifiers']:
                params=dict(locationIdentifier=pid,start=str(sample)+'T07:00:00',end=str(sample)+'T09:00:00',timeBuffer=15,
                    showPedBeginWalk=True,showCycleLength=True,showPercentDelay=False,showPedRecall=True,pedRecallThreshold=3)
                name='PedDelay-'+pid+'-'+str(sample)
                data,entries[name]=request(directory,name,definition['endpoint']+'PedDelay/getReportData',params,True)
                if not isinstance(data,list):raise ValueError('Invalid controller report')
                # Empty responses are retained and never interpreted as zero.
            receipt=dict(kind='reports',entries=entries,complete=True,windowStart=str(begin),windowEnd=end)
        verify_source(directory,receipt)
        immutable(directory/'source.json',receipt);sources[key]=dict(path=key+'/source.json',sha256=sha(encoded(receipt)))
    receipt=dict(schemaVersion=1,sources=sources)
    immutable(root/'receipt.json',receipt)
    return root/'receipt.json'


def update(args):
    workspace=args.workspace.resolve();workspace.mkdir(parents=True,exist_ok=True)
    with (workspace/'update.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        status_path=workspace/'status.json';status=read(status_path) if status_path.exists() else dict(receipts=[])
        attempted=datetime.now(timezone.utc).isoformat()
        try:
            receipts=[Path(p) for p in status.get('receipts',[])]
            for path in args.receipt:
                path=path.resolve()
                if path not in receipts:receipts.append(path)
            if not args.offline:
                registry=read(DEFINITIONS/'sources.json')
                run=args.run.resolve() if args.run else workspace/'intake'/datetime.now(timezone.utc).strftime('%Y-%m-%d-%H%M%S')
                selected=args.source or list(registry['sources'])
                new=capture(run,selected,args.since,args.until,registry)
                if new not in receipts:receipts.append(new)
            if not receipts:raise ValueError('No retained receipts; import-snapshot or supply --receipt first')
            recipe=sha(encoded(dict(receipts=[sha(p.read_bytes()) for p in receipts],version=args.version,
                command=sha(Path(__file__).read_bytes()),
                producer={p.name:sha(p.read_bytes()) for p in (ROOT/'pipelines/activity').glob('*.py')},
                definitions={p.name:sha(p.read_bytes()) for p in DEFINITIONS.iterdir() if p.is_file()})))
            output=workspace/'candidates'/recipe/args.version
            previous=Path(status['candidate']['path']) if status.get('candidate') else None
            result=prepare(receipts,output,args.version,previous)
            if result['status']=='unchanged':
                candidate=dict(status['candidate']);candidate['status']='unchanged'
            else:candidate=result
            source_status={}
            for path in receipts:
                for key,entry in read(path)['sources'].items():
                    source=read(path.parent/entry['path'])
                    source_status[key]=dict(lastSuccessfulAcquisitionUTC=max(e.get('retrievedUTC','') for e in source['entries'].values()),
                        actualThrough=max((r['through'] for r in candidate.get('sourceThrough',[]) if r['source']==key),default=None))
            status.update(status='ready-for-review',lastAttemptUTC=attempted,lastSuccessfulBuildUTC=attempted,sourceStatus=source_status,
                          receipts=[str(p) for p in receipts],candidate=candidate,error=None)
            if not args.offline:status['lastSuccessfulRefreshUTC']=attempted
            atomic(status_path,status)
            return candidate
        except Exception as exc:
            status.update(status='failed',lastAttemptUTC=attempted,error=str(exc))
            atomic(status_path,status)
            raise


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('import-snapshot');a.add_argument('output',type=Path);a.add_argument('--source-root',type=Path)
    a=sub.add_parser('update');a.add_argument('--workspace',type=Path,default=ROOT/'private/activity');a.add_argument('--offline',action='store_true')
    a.add_argument('--receipt',type=Path,action='append',default=[]);a.add_argument('--run',type=Path)
    a.add_argument('--source',choices=list(read(DEFINITIONS/'sources.json')['sources']),action='append')
    a.add_argument('--since',type=date.fromisoformat);a.add_argument('--until',type=date.fromisoformat,default=date.today())
    a.add_argument('--version',default=read(DEFINITIONS/'method.json')['methodVersion'])
    a=sub.add_parser('prepare');a.add_argument('output',type=Path);a.add_argument('--receipt',type=Path,action='append',required=True);a.add_argument('--version',default=read(DEFINITIONS/'method.json')['methodVersion']);a.add_argument('--previous',type=Path)
    a=sub.add_parser('status');a.add_argument('--workspace',type=Path,default=ROOT/'private/activity')
    a=sub.add_parser('validate');a.add_argument('package',type=Path);a.add_argument('sha256')
    a=sub.add_parser('register');a.add_argument('package',type=Path);a.add_argument('sha256');a.add_argument('--approval',type=Path,required=True)
    args=p.parse_args()
    try:
        if args.command=='import-snapshot':
            source=args.source_root or (Path(os.environ['BWP_SOURCE_REPO']) if os.environ.get('BWP_SOURCE_REPO') else None)
            if source is None:raise ValueError('Set BWP_SOURCE_REPO or --source-root to the canonical BikeWalk checkout')
            result=import_snapshot(source/read(DEFINITIONS/'sources.json')['snapshotRelativePath'],args.output)
        elif args.command=='update':
            args.since=str(args.since) if args.since else None;args.until=str(args.until);result=update(args)
        elif args.command=='prepare':result=prepare(args.receipt,args.output,args.version,args.previous)
        elif args.command=='status':
            result=read(args.workspace/'status.json')
            if result.get('candidate'):
                threshold=read(DEFINITIONS/'method.json')['thresholds']['sourceStaleDays'];today=date.today()
                result['staleSources']=[dict(site_id=r['site_id'],through=r['through']) for r in result['candidate'].get('sourceThrough',[])
                    if len(r['through'])==10 and (today-date.fromisoformat(r['through'])).days>threshold]
        elif args.command=='validate':
            manifest=read(args.package/'datapackage.json');files=checked_package(args.package,dict(dataset=DATASET,version=manifest['version'],sha256=args.sha256))
            result=dict(status='valid-bytes',files=len(files),publicationReadiness=manifest['publicationReadiness'],indexReadiness=manifest['indexReadiness'])
        else:result=register(args.package,args.sha256,args.approval)
        print(json.dumps(result,indent=2));return 0
    except Exception as exc:
        print(json.dumps(dict(status='failed',error=str(exc))),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
