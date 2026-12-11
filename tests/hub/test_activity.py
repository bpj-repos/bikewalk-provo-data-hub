"""Activity semantics, receipts, failure recovery and deterministic packages."""
import copy
import csv
import io
import json
import tempfile
import unittest
from datetime import datetime,timedelta
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from pipelines.activity.acquire import atomic,encoded,read,request,sha,verify_source
from pipelines.activity.normalize import day_interval,local_utc,normalize,periods
from pipelines.activity.analysis import index_outputs
from pipelines.activity.package import DEFINITIONS,ROOT,prepare,register,replay
from scripts.activity import update


def fixture():
    method=read(DEFINITIONS/'method.json')
    boundary=read(ROOT/method['boundary']['path'])
    stations=[];observations=[];oid=0
    for pid in ('100005179','100038866'):
        stations.append(dict(attributes=dict(id=pid,name=pid,lon=-111.68246,lat=40.24189)))
        for year,multiplier in ((2024,1),(2025,2)):
            for day in range(1,32):
                for bucket in ('AM','PM','Other'):
                    oid+=1
                    observations.append(dict(attributes=dict(siteId=int(pid),year=year,month=1,dayofmonth=day,
                        commuting_hours=bucket,travelmode='undefined' if pid=='100005179' else 'bike',count_sum=10*multiplier,ObjectId=oid)))
    def source(rows):return ({'page-001':dict(features=rows)},dict(entries={'page-001':dict(sha256='a'*64)}))
    return {'counter-sites':source(stations),'counter-observations':source(observations)},method,boundary


def receipt(root,sources):
    pointers={}
    for key,(values,_) in sources.items():
        folder=root/key;folder.mkdir(parents=True)
        entries={}
        for name,value in values.items():
            raw=encoded(value);(folder/(name+'.json')).write_bytes(raw)
            entries[name]=dict(path=name+'.json',sha256=sha(raw),bytes=len(raw),request=dict(url='https://example.invalid/'+key,parameters={}))
        r=dict(kind='reports',entries=entries,complete=True)
        atomic(folder/'source.json',r);pointers[key]=dict(path=key+'/source.json',sha256=sha(encoded(r)))
    atomic(root/'receipt.json',dict(sources=pointers));return root/'receipt.json'


class ActivityTests(unittest.TestCase):
    def test_missing_zero_partial_and_full_gap(self):
        s,m,b=fixture();s['counter-observations'][0]['page-001']['features']=s['counter-observations'][0]['page-001']['features'][:7]
        records=s['counter-observations'][0]['page-001']['features'];records[0]['attributes']['count_sum']=0
        records[-1]['attributes']['dayofmonth']=4
        _,rows=normalize(s,m,b);p=periods(rows)
        self.assertEqual(rows[0]['status'],'observed')
        self.assertTrue(any(r['value']==0 for r in rows))
        gap=next(r for r in p if r['period']=='2024-01-03');self.assertIsNone(gap['observed_sum'])
        partial=next(r for r in p if r['period']=='2024-01-04');self.assertIsNone(partial['complete_value'])
        self.assertEqual(partial['observed_sum'],10)

    def test_dst_and_ambiguous_times(self):
        for day,hours in [('2026-03-08',23),('2026-11-01',25)]:
            start,end=map(datetime.fromisoformat,day_interval(day));self.assertEqual((end-start).total_seconds()/3600,hours)
        for stamp in ('2026-03-08T02:30:00','2026-11-01T01:30:00'):
            with self.assertRaises(ValueError):local_utc(stamp)
        self.assertTrue(local_utc('2026-11-01T01:30:00-06:00').startswith('2026-11-01T07:30'))

    def test_duplicate_native_feed_and_conflict(self):
        s,m,b=fixture();rows=s['counter-observations'][0]['page-001']['features'];original=len(rows)
        duplicate=copy.deepcopy(rows[0]);duplicate['attributes']['ObjectId']=9999;rows.append(duplicate)
        _,out=normalize(s,m,b);self.assertEqual(len(out),original)
        self.assertTrue(any('identical-duplicate' in r['flags'] for r in out))
        rows[-1]['attributes']['count_sum']=100
        with self.assertRaisesRegex(ValueError,'Conflicting duplicate'):normalize(s,m,b)

    def test_negative_and_disputed_preserved_but_excluded(self):
        s,m,b=fixture();r=s['counter-observations'][0]['page-001']['features'][0]['attributes'];r['count_sum']=-2
        _,rows=normalize(s,m,b);negative=next(x for x in rows if x['value']==-2);self.assertEqual(negative['status'],'excluded')
        r.update(siteId=100038865,year=2025,month=8,count_sum=9000)
        _,rows=normalize(s,m,b);self.assertEqual(next(x for x in rows if x['value']==9000)['status'],'excluded')

    def test_unknown_schema_fails(self):
        s,m,b=fixture();s['counter-observations'][0]['page-001']['features'][0]['attributes']['commuting_hours']='Evening'
        with self.assertRaises(ValueError):normalize(s,m,b)

    def test_fixed_panel_no_reweight_for_missing_member(self):
        s,m,b=fixture();sites,rows=normalize(s,m,b);indices,_=index_outputs(rows,sites,m)
        value=next(r for r in indices if r['period']=='2025-01' and r['component']=='combined')
        self.assertEqual(value['value'],200);self.assertEqual(value['plus_minus'],0)
        rows=[r for r in rows if not(r['site_id']=='udot-counter:100038866' and r['date'].startswith('2025'))]
        indices,_=index_outputs(rows,sites,m)
        value=next(r for r in indices if r['period']=='2025-01' and r['component']=='combined')
        self.assertIsNone(value['value'])

    def test_sensitivity_envelope_and_zero_baseline(self):
        s,m,b=fixture();sites,rows=normalize(s,m,b)
        for r in rows:
            if r['site_id']=='udot-counter:100038866' and r['date'].startswith('2025'):r['value']=10
        indices,_=index_outputs(rows,sites,m);v=next(r for r in indices if r['period']=='2025-01' and r['component']=='combined')
        self.assertEqual((v['value'],v['plus_minus'],v['lower'],v['upper']),(150,50,100,200))
        for r in rows:
            if r['date'].startswith('2024'):r['value']=0
        indices,_=index_outputs(rows,sites,m);self.assertTrue(all(r['value'] is None for r in indices))

    def test_signal_empty_is_not_zero_and_units_separate(self):
        s,m,b=fixture();s['signal-report']=({'empty':[dict(locationIdentifier='6444',rawData=[],totalVolume=0)]},
            dict(entries={'empty':dict(sha256='b'*64,request=dict(url='https://x/PedestrianAggregation/getReportData',parameters=dict(startDate='2026-01-01T00:00:00',endDate='2026-01-02T00:00:00')))}))
        _,rows=normalize(s,m,b);empty=[r for r in rows if r['source']=='signal-report'];self.assertEqual(len(empty),1)
        self.assertIsNone(empty[0]['value']);self.assertEqual(empty[0]['status'],'unavailable')

    def test_query_dependent_estimate_is_retained(self):
        s,m,b=fixture();entries={};values={}
        for key,end,value in [('short','2026-01-02',10),('long','2026-02-01',20)]:
            entries[key]=dict(sha256=key,request=dict(url='https://x/PedestrianAggregation/getReportData',parameters=dict(startDate='2026-01-01T00:00:00',endDate=end+'T00:00:00')))
            values[key]=[dict(locationIdentifier='6444',rawData=[dict(timestamp='2026-01-01T00:00:00',pedestrianCount=value)])]
        s['signal-report']=(values,dict(entries=entries));_,rows=normalize(s,m,b)
        self.assertEqual([r['value'] for r in rows if r['grain']=='daily'],[20])
        self.assertEqual([r['value'] for r in rows if r['grain']=='daily-query-variant'],[10])

    def test_receipt_hash_and_pagination(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);raw=encoded(dict(objectIds=[1,2]));(p/'ids.json').write_bytes(raw)
            entry=dict(path='ids.json',sha256=sha(raw),bytes=len(raw))
            with self.assertRaisesRegex(ValueError,'completeness'):
                verify_source(p,dict(kind='arcgis',entries={'ids':entry},complete=True,count=2,objectIdField='OBJECTID'))
            (p/'ids.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError,'changed'):verify_source(p,dict(kind='reports',entries={'ids':entry},complete=True))

    def test_request_resume_checks_recipe_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);raw=b'{"value":1}';(p/'raw.json').write_bytes(raw)
            atomic(p/'one.receipt.json',dict(path='raw.json',sha256=sha(raw),bytes=len(raw),request=dict(url='https://x',parameters={},method='GET')))
            with patch('pipelines.activity.acquire.urlopen',side_effect=AssertionError('network')):
                value,_=request(p,'one','https://x');self.assertEqual(value['value'],1)
                with self.assertRaisesRegex(ValueError,'Resume request changed'):request(p,'one','https://y')

    def test_revisions_and_absence_preserve_old(self):
        s,m,b=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);first=receipt(p/'first',s);changed=copy.deepcopy(s)
            records=changed['counter-observations'][0]['page-001']['features'];records[0]['attributes']['count_sum']=42;records.pop()
            second=receipt(p/'second',changed)
            _,rows,revisions,_=replay([first,second],m,b)
            self.assertEqual(len(rows),372);self.assertEqual(len(revisions),1);self.assertEqual(revisions[0]['value'],42)
            self.assertEqual(sum('absent-latest-refresh' in r['flags'] for r in rows),1)

    def test_configuration_break_withholds_without_erasing_history(self):
        s,m,b=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);first=receipt(p/'first',s);changed=copy.deepcopy(s)
            changed['counter-sites'][0]['page-001']['features'][0]['attributes']['lon']=-111.68
            second=receipt(p/'second',changed);sites,rows,_,_=replay([first,second],m,b)
            self.assertEqual(len(sites),3)
            indices,_=index_outputs(rows,sites,m)
            self.assertTrue(all(r['value'] is None for r in indices if r['component']=='combined'))

    def test_determinism_unchanged_and_immutable_output(self):
        s,_,_=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);r=receipt(p/'source',s)
            a=prepare([r],p/'a');b=prepare([r],p/'b')
            self.assertEqual(a['sha256'],b['sha256']);self.assertEqual((p/'a.zip').read_bytes(),(p/'b.zip').read_bytes())
            self.assertEqual(prepare([r],p/'unused',previous=p/'a')['status'],'unchanged');self.assertFalse((p/'unused').exists())
            (p/'a'/'index.csv').write_text('corrupt')
            with self.assertRaisesRegex(ValueError,'Immutable'):prepare([r],p/'a')

    def test_failed_refresh_preserves_last_good(self):
        s,_,_=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);r=receipt(p/'source',s)
            args=SimpleNamespace(workspace=p/'workspace',receipt=[r],offline=True,version='2.0.0')
            first=update(args);args.offline=False;args.run=p/'run';args.source=['counter-observations'];args.since=None;args.until='2026-12-10'
            with patch('scripts.activity.capture',side_effect=RuntimeError('provider unavailable')):
                with self.assertRaises(RuntimeError):update(args)
            status=read(p/'workspace/status.json');self.assertEqual(status['status'],'failed')
            self.assertEqual(status['candidate']['sha256'],first['sha256']);self.assertTrue(status['lastSuccessfulBuildUTC'])

    def test_registration_requires_pin_and_all_reuse_decisions(self):
        s,_,_=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);r=receipt(p/'source',s);result=prepare([r],p/'candidate')
            (p/'private').mkdir();atomic(p/'releases/release-ledger.json',dict(approved=[],withdrawn=[]))
            approval=p/'approval.json';atomic(approval,dict(dataset='provo-active-transportation-activity',manifestSha256=result['sha256'],reviewer='fixture',date='2026-12-10'))
            with self.assertRaisesRegex(ValueError,'reuse'):register(p/'candidate',result['sha256'],approval,root=p)
            decision=read(approval);decision['sourceReuse']={k:dict(approved=True,evidence='synthetic fixture') for k in s};atomic(approval,decision)
            entry=register(p/'candidate',result['sha256'],approval,root=p)
            self.assertEqual(register(p/'candidate',result['sha256'],approval,root=p),entry)
            self.assertEqual(len(read(p/'releases/release-ledger.json')['approved']),1)
