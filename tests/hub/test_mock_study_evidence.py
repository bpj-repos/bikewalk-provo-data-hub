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
