from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import unittest

from danger_zones.warrant_rules import (combine, months_before, window, count_result, bounds, evaluate,
                                        crosswalk_points, treatment_level, signal_volume, school_speed_points)
from danger_zones.warrant_data import category, reviewed_context
from danger_zones.warrant_validation import replay

ROOT=Path(__file__).resolve().parents[2]
RULES={r['id']:r for r in json.loads((ROOT/'data-definitions/traffic-warrants/rules.json').read_bytes())['rules']}


def crashes(n, rule='all_way.A', *, eligible=False, injury='No Injury/PDO'):
    return [{'id':str(i),'date':'2025-06-01','manner':'Angle','modes':[], 'maneuvers':[], 'severity':injury,
             'eligibility':{rule:'eligible'} if eligible else {}} for i in range(n)]


class WarrantTests(unittest.TestCase):
    def test_three_valued_logic(self):
        self.assertEqual(combine(['met','unknown']),'unknown')
        self.assertEqual(combine(['not_met','unknown']),'not_met')
        self.assertEqual(combine(['met','unknown'],'any'),'met')
        self.assertEqual(combine(['not_met','unknown'],'any'),'unknown')

    def test_calendar_and_conflicting_dates(self):
        self.assertEqual(months_before('2024-02-29',12),date(2023,2,28))
        rows=[{'date':'2024-01-01'},{'date':'2025-01-01'}, {'date':'2023-01-01','dates':['2023-01-01','2024-07-01']}]
        self.assertEqual(len(window(rows,'2025-01-01',12)),2)

    def test_correctable_is_not_angle(self):
        c={'site_type':'intersection','leg_count':4,'crash_coverage_complete':True}
        r=evaluate(RULES['all_way.A'],crashes(6),'2026-01-01',c)
        self.assertEqual(r['status'],'unknown')
        self.assertEqual(r['branches'][0]['confirmed'],0)
        self.assertEqual(r['branches'][0]['possible'],6)
        self.assertTrue(r['branches'][0]['screeningThresholdReached'])

    def test_threshold_branches_and_full_gates(self):
        c={'site_type':'intersection','leg_count':4,'crash_coverage_complete':True}
        r=evaluate(RULES['all_way.A'],crashes(5,eligible=True),'2026-01-01',c)
        self.assertEqual(r['componentStatus'],'met');self.assertEqual(r['status'],'unknown')
        c.update(engineering_review=True,local_rule_applicable=True,dated_controls=True,geometry_applicable=True)
        self.assertEqual(evaluate(RULES['all_way.A'],crashes(5,eligible=True),'2026-01-01',c)['status'],'met')
        self.assertEqual(evaluate(RULES['all_way.A'],crashes(4),'2026-01-01',c)['componentStatus'],'not_met')
        c['leg_count']=3
        self.assertEqual(evaluate(RULES['all_way.A'],crashes(4,eligible=True),'2026-01-01',c)['componentStatus'],'met')

    def test_signal_injury_and_alternatives(self):
        c={'site_type':'intersection','leg_count':4,'crash_coverage_complete':True,'reduction_eligible':False,
           'signal_7_volume_met':True,'alternatives_trial_failed':True}
        rows=crashes(3,'signal.7',eligible=True,injury='Possible Injury')
        r=evaluate(RULES['signal.7'],rows,'2026-01-01',c)
        self.assertEqual(r['componentStatus'],'met')
        del c['alternatives_trial_failed']
        self.assertEqual(evaluate(RULES['signal.7'],rows,'2026-01-01',c)['componentStatus'],'unknown')
        c['alternatives_trial_failed']=False
        self.assertEqual(evaluate(RULES['signal.7'],rows,'2026-01-01',c)['componentStatus'],'not_met')

    def test_reduced_signal_tables_are_not_always_lower(self):
        c={'site_type':'intersection','leg_count':4,'major_lanes':2,'crash_coverage_complete':True,'reduction_eligible':True,
           'signal_7_volume_met':True,'alternatives_trial_failed':True}
        r=evaluate(RULES['signal.7'],crashes(5,'signal.7',eligible=True),'2026-01-01',c)
        self.assertEqual([b['threshold'] for b in r['branches']],[5,3,6,4,10,6,16,9])
        self.assertEqual(r['componentStatus'],'met')

    def test_unknown_coverage_does_not_prove_negative(self):
        b=bounds([], 'all_way.A',12,'2026-01-01')
        self.assertEqual(count_result(b,5,False)['status'],'unknown')
        self.assertEqual(count_result(b,5,True)['status'],'not_met')

    def test_membership_and_source_conflict_remove_confirmed_count(self):
        rows=crashes(2,eligible=True);rows[0]['uncertainMembership']=True;rows[1]['conflicts']=['date']
        b=bounds(rows,'all_way.A',12,'2026-01-01')
        self.assertEqual((b['confirmed'],b['possible']),(0,2))

    def test_right_turn_is_not_red_or_particular_approach(self):
        rows=crashes(5,'rtor.crash')
        for r in rows:r['maneuvers']=['Turning Right']
        r=evaluate(RULES['rtor.crash'],rows,'2026-01-01',{'site_type':'intersection'})
        self.assertEqual(r['status'],'unknown');self.assertIn('particular_approach',r['missing'])
        r=evaluate(RULES['rtor.crash'],rows,'2026-01-01',{'site_type':'approach'})
        self.assertEqual(r['branches'][0]['confirmed'],0)

    def test_four_hour_curve_requires_typical_day(self):
        c={'site_type':'intersection','signal_2_curve_hours':4,'engineering_review':True,
           'local_rule_applicable':True,'dated_controls':True,'geometry_applicable':True}
        r=evaluate(RULES['signal.2'],[],'2026-01-01',c)
        self.assertEqual(r['status'],'unknown');self.assertIn('typical_day',r['missing'])
        c['typical_day']=True
        self.assertEqual(evaluate(RULES['signal.2'],[],'2026-01-01',c)['status'],'met')
        c['typical_day']=False
        self.assertEqual(evaluate(RULES['signal.2'],[],'2026-01-01',c)['status'],'not_met')

    def test_volume_requires_simultaneous_distinct_hours(self):
        c={'major_lanes':1,'minor_lanes':1,'reduction_eligible':False,'hourly_vehicles':[{'hour':h,'major':500,'minor':150} for h in range(8)]}
        self.assertEqual(signal_volume(c),'met')
        c['hourly_vehicles'][7]['minor']=149
        self.assertEqual(signal_volume(c),'unknown')
        c['hourly_coverage_complete']=True
        self.assertEqual(signal_volume(c),'not_met')
        c['hourly_vehicles'][7]['hour']=6
        with self.assertRaises(ValueError):signal_volume(c)

    def test_crosswalk_scoring_and_field_review(self):
        c={'site_type':'crossing','weighted_peak_pedestrians':40,'usable_gaps':113,'transit_points':0,'land_use_points':2,'crossing_distance_feet':585,'nonmotorized_crashes':1,'sight_issue':False}
        self.assertEqual(crosswalk_points(c)[1],35)
        r=evaluate(RULES['crosswalk.score'],[],'2026-01-01',c)
        self.assertEqual(r['status'],'unknown');self.assertTrue(r['details']['specialFieldReview'])

    def test_crosswalk_table_boundary_and_treatment_not_device(self):
        c={'lanes':2,'adt':13000,'crossing_speed':40,'raised_median':False}
        self.assertEqual(treatment_level(c),'H')
        c['adt']=12000;self.assertIsNone(treatment_level(c))
        c['adt']=8000;c['crossing_speed']=30;self.assertEqual(treatment_level(c),'C')
        c['lanes']=3;self.assertEqual(treatment_level(c),'L')

    def test_crossing_warrants_and_threshold_boundaries(self):
        c = dict(site_type='crossing', school_crossing_established=True, school_peak_children=20,
                 adequate_gaps=29, evaluation_minutes=30, school_signal_remedies_considered=True,
                 signal_spacing_review=True)
        def result(**fields):
            return evaluate(RULES['signal.5'], [], '2026-01-01', c | fields)['componentStatus']
        self.assertEqual(result(), 'met')
        self.assertEqual(result(school_peak_children=19), 'not_met')
        self.assertEqual(result(adequate_gaps=30), 'not_met')
        self.assertEqual(evaluate(RULES['signal.4'], [], '2026-01-01', c)['status'], 'unknown')
        self.assertEqual(treatment_level(dict(lanes=3, crossing_speed=25)), 'L')
        self.assertEqual(treatment_level(dict(lanes=3, crossing_speed=25, adt=12000)), 'L')

    def test_approach_control_and_independent_curve(self):
        c = dict(site_type='intersection', unusual_peak=True, minor_lanes=1, leg_count=4,
                 peak_delay_vehicle_hours=4, peak_minor_vehicles=100, peak_total_vehicles=800,
                 same_peak_hour=True, rail_distance_feet=100, signal_9_curve_met=True,
                 rail_alternatives_considered=True, existing_control='uncontrolled')
        def result(key, **fields):
            return evaluate(RULES[key], [], '2026-01-01', c | fields)['componentStatus']
        self.assertEqual(result('signal.3'), 'unknown')
        self.assertEqual(result('signal.3', signal_3_curve_hours=1), 'met')
        self.assertEqual(result('signal.3', existing_control='minor-stop'), 'met')
        self.assertEqual(result('signal.9'), 'not_met')
        self.assertEqual(result('signal.9', existing_control='yield'), 'met')

    def test_failed_vehicle_route_leaves_pedestrian_route_open(self):
        rows = crashes(5, 'signal.7', eligible=True)
        hours = [dict(hour=i, major=50, minor=15) for i in range(24)]
        c = dict(site_type='intersection', leg_count=4, minor_lanes=1, major_lanes=1,
                 reduction_eligible=False, alternatives_trial_failed=True,
                 hourly_coverage_complete=True, hourly_vehicles=hours)
        for evidence, expected in [(None, 'unknown'), (True, 'met'), (False, 'not_met')]:
            c['signal_7_pedestrian_met'] = evidence
            self.assertEqual(evaluate(RULES['signal.7'], rows, '2026-01-01', c)['componentStatus'], expected)
        c.update(hourly_units=hours[:8], typical_day=True, major_85th_speed=25, hourly_coverage_complete=False)
        self.assertEqual(evaluate(RULES['all_way.D'], [], '2026-01-01', c)['componentStatus'], 'unknown')

    def test_source_label_equivalence(self):
        self.assertEqual(category('No injury'),category('No Injury/PDO'))
        self.assertEqual(category('Possible injury'),'Possible Injury')
        self.assertEqual(category('Sideswipe Same Dir'),category('Sideswipe Same Direction'))

    def test_review_requires_source_and_dates(self):
        e={'siteId':'a','field':'dated_controls','value':True,'validFrom':'2025-01-01','validUntil':'2026-01-01'}
        with self.assertRaises(ValueError):reviewed_context([e],'a','2025-06-01')
        e.update(source='https://example.org/study',sourceSha256='a'*64,locator='Page 1')
        self.assertEqual(reviewed_context([e],'a','2025-06-01')[0],{'dated_controls':True})
        self.assertEqual(reviewed_context([e],'a','2026-01-01')[0],{})

    def test_yield_conversion_preserves_uncertain_membership(self):
        rows=crashes(3)
        for r in rows:r['uncertainMembership']=True
        c={'site_type':'intersection','existing_control':'minor-stop','crash_coverage_complete':True}
        result=evaluate(RULES['yield.conditions'],rows,'2026-01-01',c)
        self.assertEqual(result['branches'][0]['confirmed'],0)
        self.assertEqual(result['branches'][0]['status'],'unknown')

    def test_school_rural_and_printed_band_gaps(self):
        c={'school_window_children':25,'gap_minutes':1.255,'urban':False,'speed_85':32,'demand_per_gap':1}
        self.assertEqual(school_speed_points(c),[None,4,3,0])
        c['urban']=True
        self.assertEqual(school_speed_points(c)[1],2)

    def test_input_hash_fail_closed(self):
        import tempfile
        from danger_zones.warrant_data import checked_input,sha
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'source';p.write_bytes(b'original');item={'path':str(p),'sha256':sha(p)}
            self.assertEqual(checked_input(item),p)
            p.write_bytes(b'changed')
            with self.assertRaises(ValueError):checked_input(item)

    def test_frozen_real_study_component_replays(self):
        result=replay(json.loads((ROOT/'data-definitions/traffic-warrants/studies.json').read_bytes())['studies'])
        self.assertEqual(result['failures'],[])
        by_id={r['studyId']:r for r in result['studies']}
        self.assertEqual(by_id['provo-6804']['checks'][0]['actual'],'met')
        self.assertEqual(by_id['provo-1847']['checks'][0]['actual'],'not_met')
        self.assertEqual(by_id['provo-4566']['checks'][0]['actual'],'not_met')
        self.assertEqual(by_id['udot-west-point-2024']['checks'][0]['actual'],'not_met')
        self.assertEqual(by_id['udot-lindon-2023']['checks'][0]['actual'],'met')
        self.assertTrue(all(r['independentEligibility']=='not-validated' for r in result['studies']))




class CrashWindowTests(unittest.TestCase):
    def test_every_day_against_brute_force(self):
        from datetime import timedelta
        rows = crashes(6, eligible=True)
        for row, stamp in zip(rows, ['2020-02-29','2021-02-28','2022-01-01',
                                     '2023-12-31','2024-02-29','2025-02-28']):
            row['date'] = stamp
        rows[2].update(dates=['2021-12-31','2022-01-01'], conflicts=['date'])
        cutoff = date(2025,2,28)
        result = evaluate(RULES['all_way.A'], rows, cutoff.isoformat(),
                          dict(site_type='intersection', leg_count=4))
        for group in result['details']['crashWindows']:
            self.assertEqual(group['calendar']['endExclusive'], '2025-01-01')
            months = group['latest']['months']
            day = months_before(cutoff, 60)
            while months_before(day, months) < months_before(cutoff,60):
                day += timedelta(days=1)
            for span in group['rolling']:
                self.assertEqual(span['firstEndExclusive'], day.isoformat())
                for _ in range(span['days']):
                    expected = bounds(rows,'all_way.A',months,day.isoformat())
                    for field in ('confirmedIds','unresolvedIds','screenedIds'):
                        self.assertEqual(span['counts'][field], expected[field])
                    day += timedelta(days=1)
                self.assertEqual(span['lastEndExclusive'], (day-timedelta(days=1)).isoformat())
            self.assertEqual(day, cutoff+timedelta(days=1))

    def test_old_hit_does_not_change_current_or_imply_coverage(self):
        rows = crashes(5, eligible=True)
        for row in rows:
            row['date'] = '2021-09-12'
        args = (RULES['all_way.A'], rows, '2026-07-01',
                dict(site_type='intersection',leg_count=4,crash_coverage_complete=True))
        result = evaluate(*args)
        self.assertEqual(result['componentStatus'], 'not_met')
        year,three = result['details']['crashWindows']
        self.assertEqual(year['calendar']['status'],'unknown')
        self.assertEqual(year['rollingSummary']['confirmed']['lastEndExclusive'],'2022-09-12')
        self.assertIsNone(three['rollingSummary']['confirmed']['firstEndExclusive'])
        self.assertNotIn('crashWindows',evaluate(*args,compare_periods=False)['details'])

    def test_signal_gates_and_historical_profile(self):
        rows = crashes(6, 'signal.7', eligible=True)
        args = dict(site_type='intersection',leg_count=4)
        result = evaluate(RULES['signal.7'], rows, '2026-01-01', args)
        self.assertEqual(result['componentStatus'], 'unknown')
        groups = result['details']['crashWindows']
        self.assertEqual(len(groups),4)
        self.assertEqual(groups[0]['calendar'],groups[0]['latest'])
        self.assertEqual(groups[1]['rollingSummary']['confirmed']['qualifyingEndpoints'],0)
        args['rule_profile']='utah-2011-study'
        old = evaluate(RULES['signal.7'], rows, '2026-01-01', args)
        self.assertEqual(len(old['details']['crashWindows']),1)


if __name__ == '__main__':
    unittest.main()
