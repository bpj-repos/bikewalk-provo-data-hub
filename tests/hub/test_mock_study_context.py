from datetime import date
import json
import tempfile
from pathlib import Path
import unittest

from scripts.mock_study_context import FILES, nearby_context, read_context_package


class MockStudyContextTests(unittest.TestCase):
    def fixture(self):
        def feature(identifier, **props):
            return {'type': 'Feature', 'id': identifier,
                    'geometry': {'type': 'Point', 'coordinates': [-111.67, 40.24]},
                    'properties': {'schoolId': 1, 'approved': True,
                                   'sourceRetrievedAt': '2026-11-15T00:00:00Z', **props}}
        layers = {name: [] for name in FILES}
        layers[FILES[0]] = [feature('school')]
        layers[FILES[1]] = [feature('route')]
        layers[FILES[2]] = [feature('guard', featureType='crossing-guard')]
        layers[FILES[3]] = [feature('stress', routeId='route', sourceDate='2026-11-14')]
        return feature('site'), layers

    def test_join_and_duplicate_site_scope(self):
        site, layers = self.fixture()
        result = nearby_context([site, site], layers, date(2026, 12, 1))
        self.assertEqual(len(result['routes']), 1)
        self.assertEqual(result['planFeatures'][0]['properties']['featureType'], 'crossing-guard')
        self.assertEqual(len(result['bicycleContext'][FILES[3]]), 1)
        self.assertEqual(result['routes'][0]['distanceMetersBySite'], {'site': 0})

    def test_future_and_planned_campus_excluded(self):
        site, layers = self.fixture()
        self.assertFalse(nearby_context([site], layers, date(2025, 1, 1))['routes'])
        layers[FILES[0]][0]['properties']['campusStatus'] = 'planned'
        result = nearby_context([site], layers, date(2026, 12, 1))
        self.assertFalse(result['routes'])
        self.assertFalse(result['planFeatures'])
        self.assertFalse(result['bicycleContext'][FILES[3]])

    def test_later_approval_excluded_even_if_snapshot_predates_review(self):
        site, layers = self.fixture()
        layers[FILES[1]][0]['properties']['approvalDate'] = '2026-12-02'
        result = nearby_context([site], layers, date(2026, 12, 1))
        self.assertFalse(result['routes'])
        self.assertFalse(result['bicycleContext'][FILES[3]])

    def test_far_or_unapproved_features_excluded(self):
        site, layers = self.fixture()
        layers[FILES[1]][0]['geometry']['coordinates'] = [-111.68, 40.24]
        layers[FILES[2]][0]['properties']['approved'] = False
        result = nearby_context([site], layers, date(2026, 12, 1))
        self.assertFalse(result['routes'])
        self.assertFalse(result['planFeatures'])
        self.assertFalse(result['bicycleContext'][FILES[3]])

    def test_undated_stress_not_used(self):
        site, layers = self.fixture()
        layers[FILES[3]][0]['properties']['sourceDate'] = None
        result = nearby_context([site], layers, date(2026, 12, 1))
        self.assertEqual(len(result['routes']), 1)
        self.assertFalse(result['bicycleContext'][FILES[3]])

    def test_bad_hash_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / FILES[0]).write_text('{}')
            (root / 'datapackage.json').write_text(json.dumps({'version': 'test', 'resources': [
                {'path': FILES[0], 'hash': 'sha256:incorrect'}]}))
            with self.assertRaisesRegex(ValueError, 'checksum'):
                read_context_package(root)
