"""Study-request leads, independent of full-warrant approval prerequisites."""
from .warrant_rules import crash_test, months_before, window

INJURIES = {'Fatal', 'Suspected Serious Injury', 'Suspected Minor Injury', 'Possible Injury'}


def certain(crash, start, end):
    return (not crash.get('uncertainMembership') and not crash.get('conflicts')
            and all(start <= day < end for day in crash.get('dates', [crash['date']])))


def evidence_counts(rows, end, months):
    start = months_before(end, months).isoformat()
    rows = sorted(window(rows, end, months), key=lambda c: c['id'])
    assigned = [c['id'] for c in rows if certain(c, start, end)]
    return {'months': months, 'start': start, 'endExclusive': end,
            'assigned': len(assigned), 'possibleAdditional': len(rows) - len(assigned),
            'assignedIds': assigned, 'possibleIds': [c['id'] for c in rows if c['id'] not in set(assigned)]}


def study_screening(rules, assessments, crashes, end, properties, context):
    """Publish bounds and leads, never infer correctability or an installation order."""
    by_rule = {r['id']: r for r in rules}
    by_id = {c['id']: c for c in crashes}
    candidates = []
    common = ['Confirm the study boundary, connected approaches and any road changes during the observation period.']

    def add(key, intervention, label, counts, pattern, questions):
        # Local study-request rubric, not an agency warrant or effectiveness score.
        severe = sum(by_id[cid].get('severity') in ('Fatal', 'Suspected Serious Injury')
                     for cid in counts['assignedIds'])
        assigned = counts['assigned']
        if severe:
            confidence = 'high'
            reason = f'{severe} assigned fatal or serious-injury crash(es) in this pattern strongly support requesting a study.'
        elif counts.get('status') == 'reached':
            confidence = 'high'
            reason = f'{assigned} assigned pattern crashes reach the comparison count of {counts["threshold"]}, strongly supporting a study request.'
        elif assigned >= 3:
            confidence = 'high'
            reason = f'{assigned} assigned crashes form a recurring pattern supporting a study request (local screening guide: at least 3).'
        elif assigned:
            confidence = 'moderate'
            reason = f'{assigned} assigned crash(es) provide a concrete basis to request investigation of this pattern.'
        else:
            confidence = 'low'
            reason = 'Only uncertain records support this lead; verify their association with this site and observation period.'
        missing = common + questions
        if counts['possibleAdditional']:
            missing += ['Resolve the additional records\' site membership, source conflicts, dates and any unknown injury severity before including them in assigned counts.']
        if counts.get('legCountAssumed'):
            missing += ['Confirm the intersection leg count; the displayed comparison uses an assumed layout.']
        candidates.append({'ruleId': key, 'intervention': intervention, 'label': label,
                           'confidence': confidence, 'confidenceReason': reason,
                           'evidence': {**counts, 'pattern': pattern, 'severeAssigned': severe},
                           'questions': missing})

    for a in assessments:
        key = a['ruleId']; rule = by_rule[key]
        if key not in ('all_way.A', 'minor_stop.crash', 'signal.7', 'rtor.crash'):
            continue
        # An unresolved approach or leg count must not suppress exploratory counts.
        variants = [context]
        if key != 'rtor.crash' and context.get('leg_count') not in (3, 4):
            variants = [{**context, 'leg_count': legs} for legs in (3, 4)]
        branches = []
        for variant in variants:
            _, raw, _ = crash_test(key, crashes, end, variant)
            for b in raw:
                ids = set(b['screenedIds']) | set(b['confirmedIds'])
                rows = [by_id[cid] for cid in sorted(ids)]
                # Unknown injury severity can only enter the possible upper bound.
                counts = evidence_counts(rows, end, b['months'])
                if b['injuryOnly']:
                    counts['assignedIds'] = [cid for cid in counts['assignedIds'] if by_id[cid].get('severity') in INJURIES]
                    counts['assigned'] = len(counts['assignedIds'])
                    counts['possibleIds'] = sorted(ids - set(counts['assignedIds']))
                    counts['possibleAdditional'] = len(counts['possibleIds'])
                reached = counts['assigned'] >= b['threshold']
                possible = counts['assigned'] + counts['possibleAdditional'] >= b['threshold']
                branches.append({**counts, 'threshold': b['threshold'], 'injuryOnly': b['injuryOnly'],
                                 'legCount': variant.get('leg_count'),
                                 'legCountAssumed': len(variants) > 1,
                                 'margin': counts['assigned'] - b['threshold'],
                                 'status': 'reached' if reached else 'possible' if possible else 'below',
                                 'pattern': 'right-turn maneuver (red indication unknown)' if key == 'rtor.crash' else 'angle or pedestrian crash pattern'})
        a['screeningBranches'] = branches
        hits = [b for b in branches if b['status'] != 'below']
        if not hits:
            continue
        best = max(hits, key=lambda b: (b['status'] == 'reached', not b['legCountAssumed'], b['margin']))
        signal = properties['control'] == 'signal-roster'
        if signal and key in ('all_way.A', 'minor_stop.crash'):
            continue
        label = {'all_way.A': 'All-way stop', 'minor_stop.crash': 'Minor-road stop',
                 'signal.7': 'Signal operations or phasing' if signal else 'Traffic signal',
                 'rtor.crash': 'No turn on red'}[key]
        intervention = 'signal-operations' if signal and key == 'signal.7' else rule['intervention']
        questions = ['Which crashes involve conflicts this treatment could address? Check movements, directions and collision diagrams.',
                     'Confirm existing controls and the applicable local standard.']
        if key == 'signal.7':
            questions += ['Measure relevant traffic or pedestrian demand and review prior measures.']
            if signal: questions += ['A signal is already listed here. Review operation and phasing; this is not a proposal to install a second signal.']
        if key == 'rtor.crash':
            questions += ['Which approach was involved, and was the right turn made on red? Right-turn records alone do not establish that.']
        add(key, intervention, label, best, best['pattern'], questions)

    # These are qualitative study leads, not invented numerical warrants.
    qualitative = [
        ('left.protected', 'protected-left-turn', 'Protected left turn',
         lambda c: any('left' in m.lower() for m in c.get('maneuvers', [])),
         'recorded left-turn involvement',
         ['Identify opposing movements and approach headings from collision diagrams; left-turn involvement alone does not establish a conflict protected phasing could address.',
          'Check permissive/protected phases, existing turn controls and their history.']),
        ('crosswalk.treatment', 'crossing-enhancements', 'Crossing improvements',
         lambda c: bool({'pedestrian', 'bicycle'} & set(c.get('modes', []))),
         'recorded pedestrian or bicycle involvement',
         ['Confirm which crashes involved crossing movements; pedestrian or bicycle involvement alone does not establish that.',
          'Measure pedestrian demand, gaps, speed, lanes and crossing distance.']),
        ('lighting', 'lighting', 'Lighting improvements',
         lambda c: 'dark' in (c.get('light') or '').lower(),
         'recorded dark conditions',
         ['Inspect illumination and visibility and compare day/night traffic exposure and crash patterns; darkness alone does not establish deficient lighting or disproportionate nighttime risk.']),
    ]
    for key, intervention, label, predicate, pattern, questions in qualitative:
        counts = evidence_counts([c for c in crashes if predicate(c)], end, 36)
        if counts['assigned'] + counts['possibleAdditional']:
            add(key, intervention, label, counts, pattern, questions)
    harm = evidence_counts([c for c in crashes if c.get('severity') in ('Fatal', 'Suspected Serious Injury')], end, 36)
    if harm['assigned'] + harm['possibleAdditional']:
        add(None, 'site-safety-review', 'Site safety review', harm,
            'recorded fatal or serious injury',
            ['Review severe-crash diagrams and current conditions to identify suitable treatments; severity alone does not select a treatment.'])
    return sorted(candidates, key=lambda c: ({'high': 0, 'moderate': 1, 'low': 2}[c['confidence']], c['label']))
