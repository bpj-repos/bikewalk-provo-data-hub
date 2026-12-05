import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class WarrantPackageTests(unittest.TestCase):
    def test_registered_packages_are_consistent_and_minimized(self):
        from scripts.build_catalog import checked_package
        ledger=json.loads((ROOT/'releases/release-ledger.json').read_bytes())
        entries=[e for e in ledger['approved'] if e['dataset']=='provo-traffic-warrant-assessments']
        self.assertTrue(entries,'New dataset requires a registered package')
        for e in entries:
            files=checked_package(ROOT/'releases/datasets'/e['dataset']/e['version'],e)
            sites=json.loads(files['sites.geojson'])['features'];ids={s['id'] for s in sites}
            self.assertEqual(len(ids),len(sites))
            records=json.loads(files['crash-evidence.json']);crashes={r['id'] for r in records}
            self.assertEqual(len(crashes),len(records))
            fields={'id','date','stateId','severity','manner','modes','maneuvers','light','sourceReferences','conflicts','canonicalSiteId','assignmentStatus'}
            for r in records:self.assertEqual(set(r),fields)
            canonical={}
            for m in json.loads(files['membership.json']):
                self.assertIn(m['siteId'],ids);self.assertIn(m['crashId'],crashes)
                if m['basis']=='canonical-road-assignment':
                    self.assertNotIn(m['crashId'],canonical);canonical[m['crashId']]=m['siteId']
            self.assertEqual(json.loads(files['independent-validation.json'])['failedChecks'],0)
            self.assertFalse(json.loads(files['validation.json'])['failures'])
            rule_ids={r['id'] for r in json.loads(files['rules.json'])['rules']}
            for key,value in files.items():
                if not key.startswith('assessments-'):continue
                for sid,detail in json.loads(value).items():
                    self.assertIn(sid,ids)
                    for candidate in detail.get('studyCandidates',[]):
                        self.assertIn(candidate['confidence'],('high','moderate','low'))
                        evidence=candidate['evidence']
                        self.assertEqual(evidence['assigned'],len(evidence['assignedIds']))
                        self.assertEqual(evidence['possibleAdditional'],len(evidence['possibleIds']))
                        self.assertTrue(set(evidence['assignedIds']+evidence['possibleIds'])<=crashes)
                        self.assertTrue(candidate['questions'])
                        self.assertTrue(candidate['confidenceReason'])
                    for a in detail['assessments']:
                        for b in a.get('screeningBranches',[]):
                            self.assertEqual(b['margin'],b['assigned']-b['threshold'])
                            expected='reached' if b['assigned']>=b['threshold'] else 'possible' if b['assigned']+b['possibleAdditional']>=b['threshold'] else 'below'
                            self.assertEqual(b['status'],expected)
                        self.assertIn(a['ruleId'],rule_ids)
                        self.assertIn(a['status'],('met','not_met','unknown','not_applicable'))
                        for b in a['branches']:
                            if 'confirmed' not in b:continue
                            self.assertLessEqual(b['confirmed'],b['possible'])
                            self.assertTrue(set(b['confirmedIds']+b['unresolvedIds'])<=crashes)


if __name__=='__main__':unittest.main()
