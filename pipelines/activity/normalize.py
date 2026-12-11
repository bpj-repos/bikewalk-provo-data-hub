"""Allowlisted native measurements and explicit coverage, never people/trip totals."""
import calendar
import math
import json
import statistics
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/Denver')
OBS_FIELDS = ['observation_id','source','source_record','site_id','physical_site','epoch','setting','date',
              'grain','bucket','mode','metric','unit','value','status','flags','start_utc','end_utc','source_sha256','configuration']
SITE_FIELDS = ['site_id','source','provider_id','name','physical_site','setting','longitude','latitude',
               'inside_provo','epoch','valid_from','valid_to','continuity_verified','boundary_sha256','notes','configuration']


def local_utc(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is not None: return dt.astimezone(timezone.utc).isoformat()
    possibilities = {dt.replace(tzinfo=TZ, fold=fold).astimezone(timezone.utc) for fold in (0,1)
                     if dt.replace(tzinfo=TZ, fold=fold).astimezone(timezone.utc).astimezone(TZ).replace(tzinfo=None)==dt}
    if len(possibilities)!=1: raise ValueError('Ambiguous or nonexistent local timestamp: '+value)
    return possibilities.pop().isoformat()


def day_interval(day):
    d=date.fromisoformat(day)
    return local_utc(str(d)+'T00:00:00'),local_utc(str(d+timedelta(days=1))+'T00:00:00')


def number(value):
    if value is None: return None
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError('Unexpected count value')
    return value


def features(values):
    return [(f,values_key) for values_key,v in sorted(values.items()) if values_key.startswith('page-') for f in v['features']]


def spatial(boundary):
    # Existing Hub GIS environment is used; no new geometry engine is introduced.
    from shapely.geometry import shape, Point
    from shapely.ops import unary_union
    geometry=unary_union([shape(f['geometry']) for f in boundary['features']])
    return lambda lon,lat: geometry.covers(Point(lon,lat))


def normalize(sources, method, boundary):
    inside=spatial(boundary); sites={}; observations={}; conflicts=[]
    def site(sid,source,pid,name,physical,setting,lon,lat,epoch='',start='',end='',continuity=False,notes=''):
        row=dict(zip(SITE_FIELDS,[sid,source,pid,name,physical,setting,lon,lat,inside(float(lon),float(lat)),
             epoch,start or '',end or '',continuity,method['boundary']['sha256'],notes,'{}']))
        sites[sid+'|'+epoch]=row
        return row
    def add(source,record,sid,physical,epoch,setting,day,grain,bucket,mode,metric,unit,value,pin,flags=None,start='',end='',estimated=False,configuration='{}'):
        value=number(value); flags=list(flags or [])
        if value is not None and value<0: flags.append('negative-count')
        status='unavailable' if value is None else 'estimated' if estimated else 'observed'
        if 'disputed-period' in flags or 'negative-count' in flags: status='excluded'
        oid='|'.join(map(str,[source,sid,day,grain,bucket,metric]))
        row=dict(zip(OBS_FIELDS,[oid,source,str(record),sid,physical,epoch,setting,day,grain,bucket,mode,metric,unit,
                                value,status,';'.join(sorted(set(flags))),start,end,pin,configuration]))
        if oid in observations:
            old=observations[oid]
            if any(old[k]!=row[k] for k in OBS_FIELDS if k not in ('source_record','source_sha256','flags')):
                raise ValueError('Conflicting duplicate native measurement: '+oid)
            old['flags']=';'.join(sorted(set(filter(None,old['flags'].split(';')))|{'identical-duplicate'}))
            old['source_record']=';'.join(sorted(set(old['source_record'].split(';'))|{str(record)}))
            old['source_sha256']=';'.join(sorted(set(old['source_sha256'].split(';'))|{pin}))
            return
        observations[oid]=row
    if 'counter-sites' in sources:
        values,receipt=sources['counter-sites']
        for f,key in features(values):
            a=f['attributes'];pid=str(a['id']); cfg=method['counterSites'].get(pid)
            if cfg is None: raise ValueError('New counter requires configuration review: '+pid)
            record=site('udot-counter:'+pid,'counter-sites',pid,a['name'],cfg['physicalSite'],cfg['setting'],a['lon'],a['lat'],
                 cfg['epoch'],cfg['validFrom'],cfg['validTo'],cfg['continuityVerified'],cfg['reason'])
            record['configuration']=json.dumps({k:a.get(k) for k in ('granularit','travelmode','directiona','firstdata','lastdata','descriptio')},sort_keys=True)
    if 'counter-observations' in sources:
        values,receipt=sources['counter-observations']
        for f,key in features(values):
            a=f['attributes'];pid=str(a['siteId']);cfg=method['counterSites'].get(pid)
            if cfg is None:raise ValueError('Unreviewed counter ID: '+pid)
            day=date(a['year'],a['month'],a['dayofmonth']).isoformat();bucket=a['commuting_hours'];mode=a['travelmode']
            if bucket not in ('AM','PM','Other') or mode not in ('bike','undefined'):raise ValueError('Unexpected counter bucket/mode')
            flags=['bucket-boundaries-unverified','calendar-timezone-provisional']
            if not cfg['continuityVerified']:flags.append('configuration-history-unresolved')
            if cfg.get('quarantineFrom') and day>=cfg['quarantineFrom']:flags.append('disputed-period')
            for exclusion in method.get('exclusions',[]):
                if exclusion['siteId']=='udot-counter:'+pid and exclusion['start']<=day<exclusion['end']:
                    if not exclusion.get('reason') or not exclusion.get('evidence'):raise ValueError('Exclusion needs evidence and reason')
                    flags.extend(['disputed-period','reviewed-exclusion:'+exclusion['reason']])
            add('counter-observations',a['ObjectId'],'udot-counter:'+pid,cfg['physicalSite'],cfg['epoch'],cfg['setting'],
                day,'daily-bucket',bucket,mode,'counter-passages','passages',a['count_sum'],receipt['entries'][key]['sha256'],flags)
    if 'mag-counter-sites' in sources:
        values,receipt=sources['mag-counter-sites']
        for f,key in features(values):
            a=f['attributes'];pid=str(a['OBJECTID']);match=method['magMatches'].get(pid)
            cfg=method['counterSites'].get(match,{})
            is_inside=inside(a['Longitude'],a['Latitude'])
            if not is_inside and pid not in ('5','17'):continue
            physical=cfg.get('physicalSite','mag:'+pid);setting=cfg.get('setting','trails')
            site('mag-counter:'+pid,'mag-counter-sites',pid,a['Site'],physical,setting,a['Longitude'],a['Latitude'],
                 notes='Duplicate provider summary of udot-counter:'+match if match else 'Annual-only; no detailed history obtained')
            for year in (2023,2024,2025):
                flags=['annual-completeness-unverified']
                if not is_inside:flags.append('outside-provo')
                if match:flags.append('dependent-provider-summary')
                add('mag-counter-sites',pid,'mag-counter:'+pid,physical,'',setting,str(year),'annual','annual','source-unspecified',
                    'annual-counter-passages','passages',a.get('Count'+str(year)),receipt['entries'][key]['sha256'],flags)
    if 'signal-locations' in sources:
        values,receipt=sources['signal-locations']; roster=next(iter(values.values()))
        rows=roster.get('value',[])
        if roster.get('@odata.nextLink') or roster.get('@odata.count',len(rows))!=len(rows):raise ValueError('Incomplete signal roster')
        by_id=defaultdict(list)
        for a in rows:by_id[str(a['locationIdentifier'])].append(a)
        for pid,epochs in sorted(by_id.items()):
            epochs.sort(key=lambda a:(a['start'],a['id']))
            for i,a in enumerate(epochs):
                site('udot-signal:'+pid,'signal-locations',pid,a['primaryName']+' / '+a['secondaryName'],
                     'signal:'+pid,'street-crossings',a['longitude'],a['latitude'],str(a['id']),a['start'],
                     epochs[i+1]['start'] if i+1<len(epochs) else '',False,'Provider configuration epoch; recall/cycle/detector history not verified')
    if 'signal-report' in sources:
        values,receipt=sources['signal-report']
        primary={}
        for key,data in values.items():
            entry=receipt['entries'][key];params=entry['request'].get('parameters',{})
            if 'PedestrianAggregation' not in entry['request']['url']:continue
            duration=(date.fromisoformat(params['endDate'][:10])-date.fromisoformat(params['startDate'][:10])).days
            for report in data:
                for point in report['rawData']:
                    identity=(str(report['locationIdentifier']),point['timestamp'][:10])
                    choice=(duration,key)
                    if identity not in primary or choice>primary[identity]:primary[identity]=choice
        for key,data in sorted(values.items()):
            entry=receipt['entries'][key];params=entry['request'].get('parameters',{})
            if not isinstance(data,list):raise ValueError('Unexpected signal report schema')
            if 'PedestrianAggregation' in entry['request']['url']:
                for report in data:
                    pid=str(report['locationIdentifier']);sid='udot-signal:'+pid
                    for point in report['rawData']:
                        day=point['timestamp'][:10];start,end=day_interval(day)
                        selected=primary[(pid,day)][1]==key
                        add('signal-report',pid,sid,'signal:'+pid,'unverified','street-crossings',day,
                            'daily' if selected else 'daily-query-variant','day' if selected else key,'pedestrian',
                            'pedat-estimated-crossings','modeled-crossings',point['pedestrianCount'],entry['sha256'],
                            ['provider-model','configuration-history-unresolved','daily-reporting-completeness-unverified'],start,end,True)
                    if not report['rawData']:
                        day=params.get('startDate','')[:10]
                        if day:
                            add('signal-report',pid,sid,'signal:'+pid,'unverified','street-crossings',day,'request-window',
                                params.get('endDate',''),'pedestrian','pedat-estimated-crossings','modeled-crossings',None,
                                entry['sha256'],['empty-response-not-zero'])
            elif 'PedDelay' in entry['request']['url']:
                for report in data:
                    pid=str(report['locationIdentifier']);phase=str(report['phaseNumber']);sid='udot-signal:'+pid
                    start,end=local_utc(report['start']),local_utc(report['end'])
                    bucket=report['start']+'/'+report['end']+'/phase:'+phase
                    plans=[{k:plan.get(k) for k in ('pedRecallMessage','averageCycleLengthSeconds','planNumber','start','end')} for plan in report.get('plans',[])]
                    configuration=json.dumps(dict(approachId=report['approachId'],timeBuffer=report['timeBuffered'],plans=plans),sort_keys=True)
                    context_flags=['configuration-history-unresolved','partial-day-window','buffer-seconds:'+str(report['timeBuffered'])]
                    if any(p.get('pedRecallMessage')=='Ped Recall On' for p in plans):context_flags.append('pedestrian-recall-on')
                    for field,metric,unit in [('pedPresses','button-presses','presses'),('cyclesWithPedRequests','requested-cycles','cycles'),
                                               ('uniquePedestrianDetections','buffered-detections','detections')]:
                        add('signal-report',str(report['approachId']),sid,'signal:'+pid,'unverified','street-crossings',report['start'][:10],
                            'request-window-phase',bucket,'pedestrian-request',metric,unit,report[field],entry['sha256'],
                            context_flags,start,end,configuration=configuration)
            else:raise ValueError('Unknown signal report endpoint')
    rows=sorted(observations.values(),key=lambda r:r['observation_id'])
    quality_flags(rows,method)
    return sorted(sites.values(),key=lambda s:(s['site_id'],s['epoch'])),rows


def quality_flags(rows,method):
    groups=defaultdict(list)
    for r in rows:
        if r['grain'] in ('daily','daily-bucket') and r['value'] is not None:
            groups[(r['site_id'],r['metric'],r['bucket'],r['date'][5:7])].append(r)
    threshold=method['thresholds']
    for group in groups.values():
        median=statistics.median(r['value'] for r in group if r['value']>=0) if any(r['value']>=0 for r in group) else 0
        for r in group:
            if r['value']>max(threshold['spikeMinimumCount'],median*threshold['spikeMedianMultiplier']):
                r['flags']+=';spike-review'
    series=defaultdict(list)
    for r in rows:
        if r['grain'] in ('daily','daily-bucket'):series[(r['site_id'],r['metric'],r['bucket'])].append(r)
    for group in series.values():
        run=[]
        for r in sorted(group,key=lambda r:r['date']):
            contiguous=run and date.fromisoformat(r['date'])-date.fromisoformat(run[-1]['date'])==timedelta(days=1)
            if not contiguous or r['value']!=run[-1]['value']:
                if len(run)>=threshold['stuckRunDays']:
                    for old in run:old['flags']+=';constant-run-review'
                run=[]
            run.append(r)
        if len(run)>=threshold['stuckRunDays']:
            for old in run:old['flags']+=';constant-run-review'


def periods(rows):
    """Complete daily totals require every source bucket. Missing days are coverage, not zeros."""
    groups=defaultdict(list);out=[]
    for r in rows:
        if r['grain'] not in ('daily','daily-bucket'):continue
        groups[(r['site_id'],r['metric'],r['date'])].append(r)
    for (sid,metric,day),parts in sorted(groups.items()):
        expected=3 if parts[0]['grain']=='daily-bucket' else 1
        usable=[r for r in parts if r['value'] is not None and r['status']!='excluded']
        flags=set(f for r in parts for f in r['flags'].split(';') if f)
        complete=len(usable)==expected
        out.append(dict(site_id=sid,physical_site=parts[0]['physical_site'],setting=parts[0]['setting'],metric=metric,
            period=day,grain='daily',unit=parts[0]['unit'],observed_sum=sum(r['value'] for r in usable) if usable else None,
            complete_value=sum(r['value'] for r in usable) if complete else None,observed_slots=len(usable),expected_slots=expected,
            coverage=len(usable)/expected,status='complete-native-slots' if complete else 'partial-or-excluded',flags=';'.join(sorted(flags))))
    by_series=defaultdict(list)
    for r in out:by_series[(r['site_id'],r['metric'])].append(r)
    for group in by_series.values():
        present={r['period'] for r in group};cursor=date.fromisoformat(min(present));end=date.fromisoformat(max(present))
        template=group[0]
        while cursor<=end:
            if str(cursor) not in present:
                out.append(dict(template,period=str(cursor),observed_sum=None,complete_value=None,observed_slots=0,
                                coverage=0,status='unavailable',flags='missing-day'))
            cursor+=timedelta(days=1)
    monthly=defaultdict(list)
    for r in out:monthly[(r['site_id'],r['metric'],r['period'][:7])].append(r)
    for (sid,metric,month),days in sorted(monthly.items()):
        expected=calendar.monthrange(int(month[:4]),int(month[5:]))[1]
        complete=[r for r in days if r['complete_value'] is not None]
        flags=set(f for r in days for f in r['flags'].split(';') if f)
        out.append(dict(site_id=sid,physical_site=days[0]['physical_site'],setting=days[0]['setting'],metric=metric,
            period=month,grain='monthly',unit=days[0]['unit'],observed_sum=sum(r['observed_sum'] for r in days if r['observed_sum'] is not None) if any(r['observed_sum'] is not None for r in days) else None,
            complete_value=sum(r['complete_value'] for r in complete) if len(complete)==expected else None,
            observed_slots=len(complete),expected_slots=expected,coverage=len(complete)/expected,
            status='complete-native-slots' if len(complete)==expected else 'partial-or-excluded',flags=';'.join(sorted(flags))))
    return out
