from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from danger_zones.fars import read_year
from danger_zones.fars_labels import display_rows
from danger_zones.fars_matching import RULE, reconcile
from danger_zones.fars_outcomes import resolved_fatalities
from danger_zones.util import sha256_json


class FarsTests(TestCase):
    def source_observation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            national, auxiliary = root/'national.zip', root/'auxiliary.zip'
            with ZipFile(national, 'w') as archive:
                archive.writestr('accident.csv', 'ST_CASE,STATE,COUNTY,YEAR,MONTH,DAY,HOUR,MINUTE,LATITUDE,LONGITUD,FATALS\n490001,49,49,2020,1,2,3,4,40.25,-111.65,1\n')
                archive.writestr('PERSON.CSV', 'ST_CASE,VEH_NO,PER_NO,PER_TYP,INJ_SEV,INJ_SEVNAME,AGE,SEX\n490001,0,1,11,2,Minor injury,30,2\n490001,1,1,1,4,Fatal injury,40,1\n')
                archive.writestr('vehicle.csv', 'ST_CASE,VEH_NO\n490001,1\n')
            with ZipFile(auxiliary, 'w') as archive:
                archive.writestr('acc_aux.csv', 'ST_CASE,A_CRAINJ\n490001,1\n')
            return read_year(2020, national, auxiliary)[0]

    def test_read_and_label_retains_raw_values_and_counts_motorist_death(self):
        row = self.source_observation()
        self.assertEqual(row['modes'], ['other-micromobility'])
        self.assertEqual(datetime.fromisoformat(row['observedAt']).utcoffset().total_seconds(), -7 * 3600)
        rows = display_rows(row)['tables']['national.person']
        self.assertEqual(rows['raw'][1]['INJ_SEV'], '4')
        self.assertEqual(rows['readable'][1]['INJ_SEV'], 'Fatal injury')
        result = resolved_fatalities({'observations': [row]})
        self.assertEqual((result['total'], result['activeTransportation']), (1, 0))

    def test_unique_clear_match_preserves_group_and_uses_portal_outcome(self):
        row = self.source_observation()
        state = {'id': 'utah-crash-portal:1', 'sourceKey': 'utah-crash-portal', 'modes': row['modes'],
                 'observedAt': row['observedAt'], 'coordinates': row['coordinates'],
                 'metadata': {'persons': [{'personType': '1', 'ageCalculated': '40', 'sex': 'M', 'injuryLevel': '4'}]}}
        group = {'id': state['id'], 'observations': [state]}
        groups = {'records': [group], 'counts': {'records': 1, 'sourceObservations': 1}}
        report = reconcile(groups, {'records': []}, {'fars': {row['id']: row}, 'farsAutoMatch': RULE})
        self.assertEqual(report[row['id']]['status'], 'automatic')
        self.assertEqual(groups['counts']['records'], 1)
        self.assertEqual(group['id'], state['id'])
        result = resolved_fatalities(group)
        self.assertEqual(len(result['personOutcomes']), 1)
        self.assertTrue(result['personOutcomes'][0]['resolvedFatal'])
        self.assertFalse(result['personOutcomes'][0]['stateReportedFatal'])

    def test_unmatched_event_requires_reviewed_admission(self):
        row = self.source_observation()
        empty = {'records': [], 'counts': {'records': 0, 'sourceObservations': 0}}
        state = {'fars': {row['id']: row}, 'farsAutoMatch': RULE}
        report = reconcile(empty, {'records': []}, state)
        self.assertEqual(report[row['id']]['status'], 'unmatched')
        self.assertFalse(empty['records'])
        state['farsDecisions'] = {row['id']: {'action': 'admit', 'basis': sha256_json(row)}}
        report = reconcile(empty, {'records': []}, state)
        self.assertEqual(report[row['id']]['acceptedGroupId'], row['id'])
        self.assertEqual(empty['counts']['records'], 1)

    def test_rebuild_excludes_a_previously_admitted_crash_outside_provo(self):
        row = self.source_observation()
        row['coordinates'] = [-111.72, 40.32]
        old = {'records': [{'id': row['id'], 'observations': [row]}]}
        new = {'records': [], 'counts': {'records': 0, 'sourceObservations': 0}}
        state = {'fars': {row['id']: row},
                 'farsDecisions': {row['id']: {'action': 'admit', 'basis': sha256_json(row)}}}
        report = reconcile(new, old, state)
        self.assertEqual(report[row['id']]['status'], 'outside-provo')
        self.assertEqual(new['records'], [])
