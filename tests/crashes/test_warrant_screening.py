from copy import deepcopy
import unittest
from tests.crashes.test_traffic_warrants import RULES, crashes
from danger_zones.warrant_rules import evaluate
from danger_zones.warrant_screening import study_screening


class StudyScreeningTests(unittest.TestCase):
    def screen(self, rows, control='unknown', legs=4):
        context={'site_type':'intersection','leg_count':legs,'crash_coverage_complete':False}
        assessments=[evaluate(r,rows,'2026-01-01',context) for r in RULES.values() if not r['historicalOnly']]
        old=deepcopy(assessments)
        candidates=study_screening(list(RULES.values()),assessments,rows,'2026-01-01',{'control':control},context)
        self.assertEqual(old,[{k:v for k,v in a.items() if k!='screeningBranches'} for a in assessments])
        return {c['intervention']:c for c in candidates},{a['ruleId']:a for a in assessments}

    def test_patterns_reach_threshold_without_approval_or_correctability(self):
        candidates,assessments=self.screen(crashes(6))
        self.assertEqual(candidates['traffic-signal']['confidence'],'high')
        self.assertEqual(candidates['all-way-stop']['evidence']['status'],'reached')
        self.assertEqual(candidates['all-way-stop']['evidence']['assigned'],6)
        self.assertEqual(assessments['all_way.A']['status'],'unknown')

    def test_possible_membership_and_unknown_geometry_reduce_confidence(self):
        rows=crashes(6)
        for r in rows:r['uncertainMembership']=True
        c,a=self.screen(rows,legs=None)
        self.assertEqual(c['traffic-signal']['confidence'],'low')
        self.assertEqual(c['traffic-signal']['evidence']['assigned'],0)
        self.assertEqual(c['traffic-signal']['evidence']['status'],'possible')
        self.assertEqual({b['legCount'] for b in a['signal.7']['screeningBranches']},{3,4})

    def test_existing_signal_and_movement_specific_leads(self):
        rows=crashes(6)
        for r in rows:r['maneuvers']=['Turning Left','Turning Right']
        c,a=self.screen(rows,control='signal-roster')
        self.assertNotIn('traffic-signal',c)
        self.assertNotIn('all-way-stop',c)
        self.assertIn('signal-operations',c)
        self.assertEqual(c['no-turn-on-red']['confidence'],'high')
        self.assertEqual(c['protected-left-turn']['evidence']['assigned'],6)
        self.assertNotIn('threshold',c['protected-left-turn']['evidence'])

    def test_severity_is_review_merit_not_specific_treatment(self):
        rows=crashes(1,injury='Fatal');rows[0]['manner']='Rear End'
        c,a=self.screen(rows)
        self.assertEqual(list(c),['site-safety-review'])
        self.assertEqual(c['site-safety-review']['confidence'],'high')
        rows[0]['light']='Dark - Lighted';rows[0]['modes']=['pedestrian']
        c,a=self.screen(rows)
        self.assertEqual(c['lighting']['confidence'],'high')
        self.assertIn('crossing-enhancements',c)

    def test_time_boundary_conflicts_unknown_severity_and_negative(self):
        rows=crashes(3,injury=None)
        rows += [{'id':'outside','date':'2026-01-01','manner':'Angle','modes':[],'maneuvers':[],'severity':'Fatal'}]
        c,a=self.screen(rows)
        injury=[b for b in a['signal.7']['screeningBranches'] if b['injuryOnly'] and b['months']==12][0]
        self.assertEqual(injury['assigned'],0)
        self.assertEqual(injury['status'],'possible')
        self.assertNotIn('site-safety-review',c)
        rows=crashes(6)
        for r in rows:r['dates']=['2022-01-01','2025-06-01']
        c,a=self.screen(rows)
        self.assertEqual(c['all-way-stop']['evidence']['assigned'],0)
        c,a=self.screen(crashes(0))
        self.assertFalse(c)
        self.assertTrue(all(b['status']=='below' for b in a['signal.7']['screeningBranches']))

    def test_evidence_order_is_deterministic(self):
        rows=crashes(6)
        for r in rows:r['maneuvers']=['Turning Left']
        c,a=self.screen(rows)
        other_c,other_a=self.screen(list(reversed(rows)))
        self.assertEqual(c,other_c)
        self.assertEqual(a['signal.7']['screeningBranches'],other_a['signal.7']['screeningBranches'])

    def test_reviewed_ineligible_crashes_do_not_support_that_threshold(self):
        rows=crashes(6)
        for r in rows:r['eligibility']={'all_way.A':'ineligible'}
        c,a=self.screen(rows)
        self.assertNotIn('all-way-stop',c)
        self.assertIn('traffic-signal',c)

    def test_all_families_use_study_support_and_keep_missing_evidence_separate(self):
        rows=crashes(6)
        for r in rows:
            r.update(maneuvers=['Turning Left','Turning Right'],modes=['pedestrian'],light='Dark - Lighted')
        c,_=self.screen(rows,legs=None)
        self.assertEqual(set(c),{'all-way-stop','minor-road-stop','traffic-signal','no-turn-on-red','protected-left-turn','crossing-enhancements','lighting'})
        for candidate in c.values():
            self.assertEqual(candidate['confidence'],'high',candidate['intervention'])
            self.assertTrue(candidate['questions'])
            self.assertTrue(candidate['evidence']['pattern'])
            self.assertEqual(candidate['evidence']['severeAssigned'],0)
        self.assertIn('assumed layout',' '.join(c['traffic-signal']['questions']))
        self.assertIn('made on red',' '.join(c['no-turn-on-red']['questions']))
        self.assertIn('permissive/protected',' '.join(c['protected-left-turn']['questions']))

    def test_qualitative_recurrence_severity_and_uncertainty_boundaries(self):
        for count,expected in [(1,'moderate'),(2,'moderate'),(3,'high'),(16,'high')]:
            with self.subTest(count=count):
                rows=crashes(count)
                for r in rows:r.update(maneuvers=['Turning Left'],modes=['bicycle'],light='Dark - Lighted')
                c,_=self.screen(rows)
                for family in ('protected-left-turn','crossing-enhancements','lighting'):
                    self.assertEqual(c[family]['confidence'],expected)
                for r in rows:r['uncertainMembership']=True
                c,_=self.screen(rows)
                for candidate in c.values():self.assertEqual(candidate['confidence'],'low')
        rows=crashes(1,injury='Suspected Serious Injury')
        rows[0].update(maneuvers=['Turning Left'],modes=['pedestrian'],light='Dark - Lighted')
        c,_=self.screen(rows)
        for candidate in c.values():
            self.assertEqual(candidate['confidence'],'high')
            self.assertEqual(candidate['evidence']['severeAssigned'],1)
        rows[0]['conflicts']=['severity']
        c,_=self.screen(rows)
        for candidate in c.values():
            self.assertEqual(candidate['confidence'],'low')
            self.assertEqual(candidate['evidence']['severeAssigned'],0)

    def test_uncertain_severe_records_do_not_inflate_assigned_support(self):
        rows=crashes(3)
        for r in rows:r['maneuvers']=['Turning Left']
        rows[1].update(severity='Fatal',uncertainMembership=True)
        rows[2]['dates']=['2022-01-01','2025-06-01']
        c,_=self.screen(rows)
        left=c['protected-left-turn']
        self.assertEqual(left['confidence'],'moderate')
        self.assertEqual(left['evidence']['assigned'],1)
        self.assertEqual(left['evidence']['severeAssigned'],0)
        self.assertEqual(left['evidence']['possibleAdditional'],2)
