import hashlib
import json
from datetime import date
from pathlib import Path
import tempfile
import unittest
from scripts.mock_study_evidence import extract, read_package, subtract_months

class MockStudyEvidenceTests(unittest.TestCase):
    def fixture(self):
        sites = [{'id': x, 'properties': {'name': x}, 'geometry': None} for x in ('a', 'b')]
        def crash(i, day, conflicts=None):
            return {'id': i, 'date': day, 'conflicts': conflicts or [], 'modes': [],
                    'manner': 'Angle', 'severity': 'No Injury/PDO', 'light': 'Daylight'}
        return {'version': 'test', 'asOfExclusive': '2026-01-01'}, {
            'sites.geojson': {'features': sites},
            'membership.json': [{'siteId': s, 'crashId': c, 'uncertain': u} for s,c,u in
                                [('a','one',False),('b','one',True),('a','two',False),('a','three',False)]],
            'crash-evidence.json': [crash('one','2025-01-01'),crash('two','2026-01-01'),
                                   crash('three','2025-05-01',['date-conflict'])]}

    def test_corridor_deduplication_and_uncertainty(self):
        m,r = self.fixture()
        out = extract(m,r,['a','b'],date(2026,1,1))
        self.assertEqual(out['windows']['12']['assigned']['crashes'],1)
        self.assertEqual(out['windows']['12']['possibleAdditional']['crashes'],1)
        self.assertEqual(len(out['evidence']),2)

    def test_exclusive_end_and_calendar_months(self):
        self.assertEqual(subtract_months(date(2024,2,29),12), date(2023,2,28))
        m,r = self.fixture()
        out = extract(m,r,['a'],date(2026,1,1))
        self.assertNotIn('two',[x['id'] for x in out['evidence']])
        self.assertEqual(out['windows']['36']['start'],'2023-01-01')

    def test_unknown_site_and_future_cutoff_rejected(self):
        m,r = self.fixture()
        with self.assertRaises(ValueError): extract(m,r,['missing'],date(2026,1,1))
        with self.assertRaises(ValueError): extract(m,r,['a'],date(2026,1,2))

    def test_changed_resource_rejected(self):
        _,r = self.fixture()
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder); resources=[]
            for name,value in r.items():
                raw=json.dumps(value).encode();(p/name).write_bytes(raw)
                resources.append({'path':name,'hash':'sha256:'+hashlib.sha256(raw).hexdigest()})
            (p/'datapackage.json').write_text(json.dumps({'resources':resources}))
            read_package(p)
            (p/'membership.json').write_text('[]')
            with self.assertRaisesRegex(ValueError,'checksum'):read_package(p)


class ReviewPacketTests(unittest.TestCase):
    def test_pinned_scopes_and_history(self):
        from scripts.mock_study_evidence import review_packet, DEFAULT_PACKAGE
        junction = 'provo-city-intersection:cebf16734b497c3e1dcd3e29'
        segment = 'provo-city:263482'
        packet = review_packet(DEFAULT_PACKAGE, [junction, segment])
        self.assertEqual(len(packet['currentRules']), 34)
        site = packet['components'][junction]
        self.assertEqual(site['windows']['36']['assigned']['crashes'], 4)
        branches = site['crashWindows']['all_way.A']['branches']
        self.assertEqual([b['latest']['months'] for b in branches], [12, 36])
        self.assertEqual(branches[1]['calendar']['endExclusive'], '2026-01-01')
        self.assertNotIn('crashWindows', packet['components'][segment])
        self.assertIn('adequate_gaps', site['pinnedMissing']['signal.5'])
        self.assertTrue(site['schoolContext']['planFeatures'])
        self.assertEqual(len(packet['union']['evidence']),
                         len(set().union(*(set(item['assigned'] + item['possible'])
                                           for item in packet['components'].values()))))
        older = review_packet(DEFAULT_PACKAGE, [junction], date(2025, 1, 1))
        self.assertNotIn('pinnedMissing', older['components'][junction])
        self.assertFalse(older['components'][junction]['schoolContext']['planFeatures'])

    def test_historical_four_leg_comparisons(self):
        # Provo 4517 and 6534. Preserve the Fir Avenue vs Fir Circle name discrepancy.
        from scripts.mock_study_evidence import DEFAULT_PACKAGE
        m, resources = read_package(DEFAULT_PACKAGE)
        for suffix, total in [('5f85ac73509e26efefae4398', 2), ('9c102cc9376513b45c02cb67', 0)]:
            data = extract(m, resources, ['provo-city-intersection:' + suffix], date(2025, 1, 1))
            window = data['windows']['36']
            self.assertEqual(window['assigned']['crashes'], total)
            self.assertEqual(window['possibleAdditional']['crashes'], 0)


class ReplayTests(unittest.TestCase):
    def test_duplicates_missing_and_uncertainty(self):
        from scripts.replay_crash_windows import score, select
        test = dict(criterion='all_way.A', result='met')
        studies = [dict(studyId='a', studyDate='2025', tests=[test,test], siteIds=[]),
                   dict(studyId='b', studyDate='2025', tests=[dict(test,result='not_reported')], siteIds=[])]
        cases = list(select(studies, []))
        self.assertEqual(len(cases),2)
        cases[0]['screen'] = {k:dict(assigned='not_met', includingUncertain='met')
                              for k in ('latest','calendar','rolling')}
        totals = score(cases, studies)['totals']
        self.assertEqual(totals['calendar']['assigned']['fn'],1)
        self.assertEqual(totals['rolling']['includingUncertain']['tp'],1)
