import tempfile
import unittest
from pathlib import Path
from scripts.discover_neighborhood_studies import scan, changes
from scripts.neighborhood_studies import validate, candidate, encode, read, INVENTORY


class Studies(unittest.TestCase):
    def test_scan(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            def fixture(url):
                return b'<a href="/DocumentCenter/View/818281/name">Study</a>' if 'District' in url else b'%PDF-first'
            self.assertIn('818281',scan(root,fixture)['added'])
            self.assertFalse(any(scan(root,fixture).values()))
            self.assertEqual(['818281'],scan(root,lambda u:fixture(u).replace(b'first',b'new'))['revised'])
            before=(root/'last-success.json').read_bytes()
            with self.assertRaises(ValueError):
                scan(root,lambda u:b'bad response')
            self.assertEqual(before,(root/'last-success.json').read_bytes())
            self.assertEqual(['a'],changes({'a':{}},{})['missing'])

    def test_incomplete_review(self):
        data=dict(studies=[],sources=[],sites=dict(type='FeatureCollection',features=[]))
        validate(data)
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            for key,rows in data.items():
                (root/(key+('.geojson' if key=='sites' else '.json'))).write_bytes(encode(rows))
            (root/'review.json').write_bytes(encode(dict(legacy={},documents=[],blockers=[])))
            with self.assertRaisesRegex(ValueError,'prior records'):
                candidate(root)

    def test_scoped_speed_evidence(self):
        source=dict(sourceVersionId='source',documentId='123',title='Test study',
                    url='https://www.provo.gov/DocumentCenter/View/123',sha256='a'*64,
                    documentDate=None,retrievedAt='2026-01-01')
        cite=[dict(sourceVersionId='source',locator='Slide 2')]
        observation=dict(id='speed',metric='Mean speed',value=24,unit='mph',period='AM',
                         direction='East',sampleId=None,sampleSize=30,scope='study',citations=cite)
        outcome=dict(id='action',scope=['segment'],stage='recommendation',status='recommended',
                     intervention='Signs',action='Review signs',date=None,observationIds=['speed'],
                     citations=cite,relatedOutcomeId=None)
        study=dict(studyId='sample',revision=1,agency='Provo',districts=['East'],title='Example',
                   topics=['Speed'],studyDate='2025',presentationDate=None,location='Test street',
                   siteIds=['segment'],summary='Review signs',limitations=[],observations=[observation],
                   tests=[],outcomes=[outcome],citations=cite,relatedStudyIds=[],crashRefs=None)
        feature=dict(type='Feature',id='segment',geometry=dict(type='LineString',
                     coordinates=[[-111.66,40.24],[-111.66,40.25]]),properties=dict(
                     label='Test',kind='segment',hubSiteIds=[],studyIds=['sample']))
        data=dict(studies=[study],sources=[source],sites=dict(type='FeatureCollection',features=[feature]))
        validate(data)
        outcome['status']='completed'
        with self.assertRaisesRegex(ValueError,'completion'):
            validate(data)
        outcome.update(status='recommended',observationIds=['missing'])
        with self.assertRaisesRegex(ValueError,'measurement'):
            validate(data)
