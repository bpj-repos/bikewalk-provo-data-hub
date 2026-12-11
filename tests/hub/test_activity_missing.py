"""Missing source estimates must pass independent evidence, never zero-fill or reweight."""
import calendar
import copy
import unittest
from unittest.mock import patch
from pipelines.activity.analysis import index_outputs
from pipelines.activity.missing import blocks,complete_index,evaluate
from pipelines.activity.normalize import normalize
from tests.hub.test_activity import fixture


def full_fixture():
    sources,method,boundary=fixture();records=[];oid=0
    for year in (2023,2024,2025,2026):
        for month in range(1,13 if year<2026 else 7):
            for pid in (100005179,100038866):
                for day in range(1,calendar.monthrange(year,month)[1]+1):
                    for bucket in ('AM','PM','Other'):
                        oid+=1
                        value=10 if year==2024 else 10+(month%3-1)*.2
                        if year==2025 and month<=6 and pid==100005179:value+=.1 if month%2 else -.1
                        records.append(dict(attributes=dict(siteId=pid,year=year,month=month,dayofmonth=day,
                            commuting_hours=bucket,travelmode='undefined' if pid==100005179 else 'bike',count_sum=value,ObjectId=oid)))
    sources['counter-observations'][0]['page-001']['features']=records
    sites,rows=normalize(sources,method,boundary)
    return sites,rows,method


class MissingActivityTests(unittest.TestCase):
    def test_partial_month_uses_observed_days_without_downward_penalty(self):
        sites,rows,m=full_fixture()
        rows=[r for r in rows if not(r['site_id']=='udot-counter:100038866' and r['date'].startswith('2026-05') and int(r['date'][-2:])>14)]
        index,_=index_outputs(rows,sites,m);out,parts,*_=complete_index(index,rows,sites,m)
        r=next(r for r in out if r['period']=='2026-05' and r['component']=='combined')
        self.assertAlmostEqual(r['value'],102);self.assertEqual(r['availability'],'partly-estimated')
        p=next(p for p in parts if p['period']=='2026-05' and p['site_id']=='udot-counter:100038866')
        self.assertEqual(p['estimation_method'],'partial-period-stratified-mean')
        self.assertLess(p['minimum_native_stratum_coverage'],.5);self.assertGreater(p['minimum_native_stratum_coverage'],.35)

    def test_temporal_leakage_is_rejected(self):
        sites,rows,m=full_fixture();m['missingSources']['calibration']=['2023-10','2025-06']
        index,_=index_outputs(rows,sites,m)
        with self.assertRaisesRegex(ValueError,'separate chronological'):complete_index(index,rows,sites,m)

    def test_disjoint_blocks_do_not_bridge_gaps(self):
        self.assertEqual(blocks(['2025-01','2025-02','2025-04','2025-05','2025-06'],2),[['2025-01','2025-02'],['2025-04','2025-05']])

    def test_one_source_missing_keeps_weight_and_widens_range(self):
        sites,rows,m=full_fixture()
        rows=[r for r in rows if not(r['site_id']=='udot-counter:100005179' and r['date'].startswith('2026-05'))]
        old,_=index_outputs(rows,sites,m);out,parts,validation,cases,models=complete_index(old,rows,sites,m)
        r=next(r for r in out if r['period']=='2026-05' and r['component']=='combined')
        self.assertEqual(r['availability'],'partly-estimated');self.assertEqual(r['observed_weight'],.5);self.assertEqual(r['estimated_weight'],.5)
        self.assertAlmostEqual(r['value'],102);self.assertGreater(r['prediction_plus_minus'],0)
        self.assertGreaterEqual(r['plus_minus'],r['prediction_plus_minus'])
        missing=next(p for p in parts if p['period']=='2026-05' and p['status']=='estimated')
        self.assertIsNone(missing['observed_index']);self.assertEqual(missing['weighted_estimated'],51)
        self.assertEqual({c['scenario'] for c in cases},{'whole-source-month','scattered-third-of-days','trailing-half-month'})
        self.assertEqual(models[missing['site_id']]['horizons']['1']['evaluation_blocks'],10)

    def test_all_sources_missing_and_long_outage_remain_unavailable(self):
        sites,rows,m=full_fixture()
        rows=[r for r in rows if not (r['date']>='2026-05-01' and r['site_id']=='udot-counter:100005179')]
        old,_=index_outputs(rows,sites,m);out,*_=complete_index(old,rows,sites,m)
        june=next(r for r in out if r['period']=='2026-06' and r['component']=='combined')
        self.assertIsNone(june['value']);self.assertIn('insufficient-calibration-blocks',june['reasons'])
        rows=[r for r in rows if not r['date'].startswith('2026-05')]
        # A month with no panel observations still exists when another source supplies the month.
        old,_=index_outputs(rows,sites,m)
        april=next(r for r in old if r['period']=='2026-04' and r['component']=='combined')
        old.append(dict(april,period='2026-05',value=None,plus_minus=None,lower=None,upper=None,reasons='insufficient-matched-strata'))
        out,*_=complete_index(old,rows,sites,m)
        may=next(r for r in out if r['period']=='2026-05' and r['component']=='combined')
        self.assertIsNone(may['value']);self.assertIn('too-much-panel-missing',may['reasons'])

    def test_credible_zero_is_never_estimated(self):
        sites,rows,m=full_fixture()
        for r in rows:
            if r['date'].startswith('2026-05') and r['site_id']=='udot-counter:100005179':r['value']=0
        old,_=index_outputs(rows,sites,m);out,parts,*_=complete_index(old,rows,sites,m)
        value=next(p for p in parts if p['period']=='2026-05' and p['site_id']=='udot-counter:100005179')
        self.assertEqual(value['status'],'observed');self.assertEqual(value['observed_index'],0);self.assertIsNone(value['estimated_index'])

    def test_evaluation_cannot_change_model_or_calibrated_interval(self):
        sites,rows,m=full_fixture();index,_=index_outputs(rows,sites,m)
        series={}
        for r in index:
            if r['component'] in ('trails','on-street-bicycle-counters'):
                sid=m['panel'][0 if r['component']=='trails' else 1]['siteId'];series.setdefault(r['period'],{})[sid]=r['value']
        before,_,_=evaluate(series,m['panel'],m['missingSources'])
        for month,values in series.items():
            if '2025-07'<=month<='2026-04':values[m['panel'][0]['siteId']]=500
        after,_,_=evaluate(series,m['panel'],m['missingSources'])
        sid=m['panel'][0]['siteId']
        self.assertEqual(before[sid]['method'],after[sid]['method']);self.assertEqual(before[sid]['scale'],after[sid]['scale'])
        self.assertEqual(before[sid]['horizons']['1']['site_base_half_width'],after[sid]['horizons']['1']['site_base_half_width'])
        self.assertFalse(after[sid]['horizons']['1']['eligible'])

    def test_configuration_change_cannot_be_imputed_away(self):
        sites,rows,m=full_fixture();sites[0]['notes']='configuration or location changed'
        old,_=index_outputs(rows,sites,m);out,*_=complete_index(old,rows,sites,m)
        may=next(r for r in out if r['period']=='2026-05' and r['component']=='combined')
        self.assertIsNone(may['value']);self.assertIn('configuration-change',may['reasons'])
