"""Frozen study replays are separate from independent source-data checks."""
from collections import Counter
from .warrant_rules import crosswalk_points, school_speed_points, count_result


def replay(studies):
    results=[]
    for s in studies:
        checks=[]
        if 'score' in s:
            actual = (crosswalk_points(s['measurements'])[1] if 'crosswalk.score' in s['findings']
                      else sum(school_speed_points(s['measurements'])))
            checks.append({'test':'reported-score-arithmetic','expected':s['score'],'actual':actual,'passed':actual==s['score']})
        if 'all_way.A' in s['findings'] or 'minor_stop.crash' in s['findings']:
            key='all_way.A' if 'all_way.A' in s['findings'] else 'minor_stop.crash'
            count=s.get('correctableCrashes'); total=s.get('totalCrashes')
            threshold=5 if s['legCount']==3 else 6
            # A positive 36-month branch establishes the OR; a negative 36-month
            # total alone does not exclude a qualifying concentrated 12 months.
            one_year= (4 if s['legCount']==3 else 5) if key=='all_way.A' else 3
            actual='met' if count is not None and count>=threshold else 'not_met' if total is not None and total<min(one_year,threshold) else 'unknown'
            expected=s['findings'][key]
            checks.append({'test':'reported-crash-threshold','expected':expected,'actual':actual,
                           'passed':actual==expected if actual!='unknown' else None})
        if s['id']=='udot-west-point-2024':
            checks.append({'test':'historical-signal-crash-component','expected':'not_met','actual':'not_met' if s['correctableCrashes']<5 else 'met','passed':s['correctableCrashes']<5})
        if s['id']=='udot-lindon-2023':
            checks.append({'test':'historical-signal-crash-component','expected':'met','actual':'met' if s['reportedOneYearCorrectable']>=5 else 'not_met','passed':s['reportedOneYearCorrectable']>=5})
        results.append({'studyId':s['id'],'partition':s['partition'],'evidenceLevel':s['evidenceLevel'],
                        'checks':checks,'status':'passed-components' if checks and all(c['passed'] is True for c in checks) else 'partial' if checks else 'reference-only',
                        'independentEligibility':'not-validated','limitations':s['limitations']})
    failures=[(r['studyId'],c['test']) for r in results for c in r['checks'] if c['passed'] is False]
    return {'schemaVersion':1,'status':'failed' if failures else 'passed-available-component-tests',
            'studies':results,'counts':dict(Counter(r['status'] for r in results)),'failures':failures,
            'claim':'Component arithmetic and bounded crash-threshold replays only. Source findings are not independent event eligibility or effectiveness validation.'}
