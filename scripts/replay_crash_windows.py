"""Private retrospective screen. Freeze site-based estimates before joining reported findings."""
import argparse
from datetime import date
from pathlib import Path

from pipelines.crashes.src.danger_zones.warrant_rules import evaluate
from scripts.mock_study_evidence import DEFAULT_PACKAGE, ROOT, extract, read_package
from scripts.neighborhood_studies import digest, encode, read, require

RULES = {'all_way.A', 'minor_stop.crash', 'old_all_way.B', 'signal.7'}
PERSPECTIVES = ('latest', 'calendar', 'rolling')


def select(studies, features):
    sites = {f['id']: f['properties']['hubSiteIds'] for f in features}
    for study in studies:
        # Repeated presentations of the same criterion are one study.
        keys = RULES.intersection(t['criterion'] for t in study['tests'])
        for key in sorted(keys):
            ids = sorted({sid for site in study['siteIds'] for sid in sites[site]})
            yield dict(study=study['studyId'], rule=key, sites=ids,
                       date=study['studyDate'] or study['presentationDate'])


def predict(case, manifest, resources, rules):
    if len(case['sites']) != 1 or not case['date']:
        return dict(case, abstain='unresolved site or date')
    when = case['date']
    # Do not invent a day within a partial month or observe later events.
    cutoff = min(date.fromisoformat(when + '-01' * (2-when.count('-'))),
                 date.fromisoformat(manifest['asOfExclusive']))
    selection = extract(manifest, resources, case['sites'], cutoff)
    site = selection['sites'][0]['properties']
    if site['siteType'] != 'intersection' or site.get('legCount') not in (3,4):
        return dict(case, abstain='unresolved geometry')
    context = dict(site_type='intersection', leg_count=site['legCount'])
    rows = [dict(r, uncertainMembership=not r['certainAssignment']) for r in selection['evidence']]
    assessment = evaluate(rules[case['rule']], rows, cutoff.isoformat(), context)
    comparisons = assessment['details']['crashWindows']
    certain = {r['id'] for r in rows if r['certainAssignment']}
    results = {}
    for mode in PERSPECTIVES:
        branches = []
        for group in comparisons:
            sample = ([s['counts'] for s in group['rolling']] if mode == 'rolling' else [group[mode]])
            counts = [len(certain.intersection(b['screenedIds'])) for b in sample]
            first = sample[0]
            branches.append(dict(months=first['months'], injury=first['injuryOnly'],
                                 threshold=first['threshold'], assigned=max(counts),
                                 includingUncertain=max(b['screened'] for b in sample)))
        results[mode] = dict(branches=branches, **{
            field: 'met' if any(b[field] >= b['threshold'] for b in branches) else 'not_met'
            for field in ('assigned','includingUncertain')})
    return dict(case, cutoff=cutoff.isoformat(), legs=site['legCount'], screen=results,
                fullStatus=assessment['status'])


def score(predictions, studies):
    reported = {(s['studyId'], k): sorted({t['result'] for t in s['tests'] if t['criterion']==k})
                for s in studies for k in RULES}
    rows = []
    for item in predictions:
        actual = reported[item['study'], item['rule']]
        reason = item.get('abstain')
        if actual not in (['met'], ['not_met']):
            reason = 'no single reported binary result'
        rows.append(dict(study=item['study'], rule=item['rule'], actual=actual, excluded=reason))
    totals = {}
    for mode in PERSPECTIVES:
        totals[mode] = {}
        for field in ('assigned','includingUncertain'):
            counts = dict(tp=0, fp=0, tn=0, fn=0)
            for item, row in zip(predictions, rows):
                if row['excluded']:
                    continue
                estimate = item['screen'][mode][field]
                counts[('t' if estimate == row['actual'][0] else 'f') +
                       ('p' if estimate == 'met' else 'n')] += 1
            totals[mode][field] = counts
    return dict(cases=rows, totals=totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    require((ROOT/'private').resolve() in args.output.resolve().parents, 'use a new private output directory')
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    studies = read(args.candidate/'studies.json')
    features = read(args.candidate/'sites.geojson')['features']
    manifest, resources = read_package(DEFAULT_PACKAGE)
    rules = {r['id']:r for r in read(ROOT/'data-definitions/traffic-warrants/rules.json')['rules']}
    predictions = [predict(c, manifest, resources, rules) for c in select(studies, features)]
    payload = encode(dict(package=manifest['version'], manifest=digest((DEFAULT_PACKAGE/'datapackage.json').read_bytes()),
                          evaluator=digest((ROOT/'pipelines/crashes/src/danger_zones/warrant_rules.py').read_bytes()),
                          method=digest(Path(__file__).read_bytes()),
                          rules=digest(encode(rules)), predictions=predictions))
    (args.output/'predictions.json').write_bytes(payload)
    result = score(predictions, studies)
    (args.output/'comparison.json').write_bytes(encode(dict(result, predictionsSha256=digest(payload))))
    print(encode(result['totals']).decode())


if __name__ == '__main__':
    main()
