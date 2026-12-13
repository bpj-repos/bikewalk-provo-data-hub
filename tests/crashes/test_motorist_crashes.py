import gzip
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from danger_zones.motorist_crashes import (
    check_disjoint, public_id, restore_factors, select, vehicle_scope,
)
from scripts import motorist_crashes as pipeline
from tests.crashes.test_motor_vehicle_candidate import case


def event(key='1'):
    metadata = case()
    metadata['crash']['City_Geo'] = 'Provo'
    return dict(id='utah-crash-portal:'+key, sourceKey='utah-crash-portal', sourceRecordId=key,
                sourceSnapshotId='old', modes=[], metadata=metadata, timePrecision='second',
                observedAt='2026-01-03T12:00:00-07:00', coordinates=[-111.66, 40.23])


class MotoristTests(unittest.TestCase):
    def test_whole_factor_recovery_requires_exact_rosters_and_occurrence(self):
        old = event()
        old['metadata']['persons'].append(dict(vehicleNumber='1', personType='2', personType_label='Passenger'))
        current = deepcopy(old)
        current['metadata']['persons'].reverse()
        current['metadata']['rollups'] = []
        current['sourceSnapshotId'] = 'new'
        restored = restore_factors(current, old)
        self.assertEqual(restored['rollupsFrom'], 'old')
        self.assertEqual(restored['sourceSnapshotId'], 'new')
        self.assertEqual(current['metadata']['rollups'], [])
        for change in (lambda o: o['metadata']['persons'].pop(), lambda o: o.update(observedAt='other'),
                       lambda o: o['metadata']['rollups'].append({'pedestrian_involved': 'Y'}),
                       lambda o: o['metadata']['vehicles'][0].update(vehicleManeuver='7')):
            revised = deepcopy(current)
            change(revised)
            self.assertNotIn('rollupsFrom', restore_factors(revised, old))

    def test_at_precedence_nested_aliases_and_nearby_different_ids(self):
        row = event()
        portal = {'1': row}
        groups, _, _ = select(portal, {}, {'records': []}, {})
        self.assertEqual(set(groups), {'1'})
        with self.assertRaisesRegex(ValueError, 'overlap'):
            check_disjoint(groups, {'1'})
        for o in (dict(row, sourceKey='udot-crashes', coordinates=None),
                  dict(event('2'), sourceKey='udot-crashes', statePortal=row),
                  event('3')):
            groups, decisions, _ = select(portal, {}, {'records': [{'observations': [o]}]}, {})
            self.assertFalse(groups)
            self.assertNotEqual(decisions['1']['status'], 'included')

    def test_state_and_police_conflicts_are_withheld(self):
        portal = {'1': event()}
        for other in (dict(event(), modes=['pedestrian']), dict(event(), coordinates=[-111.55, 40.22])):
            self.assertFalse(select(portal, {'1': other}, {'records': []}, {})[0])
        module = 'danger_zones.motorist_crashes.'
        with patch(module+'at_evidence', return_value=(set(), {}, [{}])), patch(module+'candidate_rows'), \
                patch(module+'review', return_value=[{'police': {'id': 'local'},
                      'candidates': [{'stateId': '1', 'tier': 'contradictory-evidence'}]}]):
            groups, decisions, leads = select(portal, {}, {}, {})
            self.assertFalse(groups)
            self.assertEqual(decisions['1']['status'], 'unresolved')
            self.assertIn('1', leads)

    def test_motorcycle_unknown_and_mixed_vehicle_scopes(self):
        truck = case()['vehicles']
        moto = case('Motorcycle (2 wheels)')['vehicles']
        self.assertEqual(vehicle_scope(truck), 'only')
        self.assertEqual(vehicle_scope(truck + moto), 'some')
        self.assertEqual(vehicle_scope(case('Unknown')['vehicles']), 'none')
        self.assertEqual(vehicle_scope(moto), 'none')

    def test_new_city_delivery_updates_corrects_and_preserves_other_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inputs = []
            for index, keys in enumerate((['1', '2'], ['2', '3'])):
                pin = pipeline.digest(index)
                folder = root/'incident-inputs'/pin
                folder.mkdir(parents=True)
                (folder/'records.xlsx').write_bytes(pipeline.encoded(index))
                inputs.append(dict(sha256=pin, kind='portal', scope='collection',
                                   filters={**pipeline.FILTERS, 'Date Selection': 'example'}))
                records = [dict(event(k), sourceSnapshotId=pin) for k in keys]
                if index:
                    records[0]['modes'] = ['pedestrian']
                cache = folder/'portal-test.json.gz'
                cache.write_bytes(gzip.compress(pipeline.encoded(dict(records=records, filters=inputs[-1]['filters']))))
                pipeline.atomic(cache.with_suffix('.receipt.json'), dict(parserSha256='test', sha256=pipeline.sha(cache)))
            with patch.object(pipeline, 'portal_parser_hash', return_value='test'):
                def included(receipts):
                    rows, _ = pipeline.city_rows(root, receipts)
                    return set(select(rows, {}, {'records': []}, {})[0])
                self.assertEqual(included(inputs[:1]), {'1', '2'})
                self.assertEqual(included(inputs), {'1', '3'})
                cache.write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    included(inputs)

    def test_pointer_retry_stale_check_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'collection'
            path = root/'at.json'
            pipeline.atomic(path, {'records': []})
            inputs = [{'atCollection':'first'}, {'path':str(path)}]
            def build(root, args, stage):
                row = event()
                row_group = {'observations': [row], 'mapId': public_id('1'), 'mapPoint':row['coordinates']}
                payload = {'records-2026.json.gz': [row_group],
                           'review.json.gz': {'decisions': {'1': {'year':2026, 'status':'included'}}}}
                for name, data in payload.items():
                    (stage/name).write_bytes(gzip.compress(pipeline.encoded(data)))
                pipeline.atomic(stage/'manifest.json', dict(
                    dataset=pipeline.DATASET, dependencies=args[0],
                    resources={n:pipeline.sha(stage/n) for n in payload},
                    totals=dict(included=1, mapped=1, excluded=0, unresolved=0)))
            with patch.object(pipeline, 'sources', return_value=inputs), patch.object(pipeline, 'build', side_effect=build) as builder:
                first = pipeline.refresh(root)
                self.assertEqual(pipeline.refresh(root)['status'], 'unchanged')
                inputs[0] = {'atCollection':'second'}
                with self.assertRaisesRegex(ValueError, 'stale'):
                    pipeline.refresh(root, verify_only=True)
                with self.assertRaisesRegex(ValueError, 'advanced'):
                    pipeline.refresh(root, expected='first')
                second = pipeline.refresh(root)
                self.assertNotEqual(first['sha256'], second['sha256'])
                inputs[0] = {'atCollection':'first'}
                self.assertEqual(first['sha256'], pipeline.refresh(root)['sha256'])
                self.assertEqual(builder.call_count, 2)
                (Path(first['path'])/'records-2026.json.gz').write_bytes(b'corrupt')
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    pipeline.refresh(root)

    def test_failed_refresh_returns_partial_after_intake(self):
        from scripts.update_crashes import run
        with patch('sys.argv', ['update_crashes.py','--offline']), patch('scripts.update_crashes.producer_preflight'), \
                patch('scripts.update_crashes.main', return_value={'releaseId':'test'}), \
                patch('scripts.update_crashes.read_json', return_value={'sha256':'pin'}), \
                patch('scripts.crash_summaries.pending_work', return_value={'pending':[]}), \
                patch('scripts.crash_road_segments.refresh', return_value={}), \
                patch('scripts.motorist_crashes.refresh', side_effect=ValueError('mismatch')), redirect_stdout(StringIO()) as output:
            self.assertEqual(run(), 1)
            self.assertEqual(json.loads(output.getvalue())['blockedStage'], 'motoristOnly')
