"""Source-qualified screening, with unknown evidence preserved through AND/OR tests.

These tests do not infer preventability, heading, phase, or an installation order.
Context values enter through the dated, source-referenced evidence intake.
"""
from calendar import monthrange
from datetime import date, timedelta
from bisect import bisect_left, bisect_right
from functools import lru_cache
import math


def combine(values, mode='all'):
    values = [v for v in values if v != 'not_applicable']
    if not values:
        return 'not_applicable'
    decisive, other = ('not_met', 'met') if mode == 'all' else ('met', 'not_met')
    return decisive if decisive in values else 'unknown' if 'unknown' in values else other


def months_before(day, months):
    day = date.fromisoformat(day) if isinstance(day, str) else day
    year, month = divmod(day.year * 12 + day.month - 1 - months, 12)
    return day.replace(year=year, month=month + 1, day=min(day.day, monthrange(year, month + 1)[1]))


def window(crashes, end, months):
    """Half-open local occurrence dates, ending at the explicit as-of boundary."""
    end = date.fromisoformat(end) if isinstance(end, str) else end
    start = months_before(end, months)
    return [c for c in crashes if any(start.isoformat() <= d < end.isoformat() for d in c.get('dates',[c.get('date')]) if d)]


def test(value, threshold=True, op='ge'):
    if value is None:
        return 'unknown'
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('Non-finite evidence')
    comparisons = {'ge': lambda: value >= threshold, 'gt': lambda: value > threshold,
                   'le': lambda: value <= threshold, 'lt': lambda: value < threshold,
                   'eq': lambda: value == threshold}
    return 'met' if comparisons[op]() else 'not_met'


def screened(crash, rule):
    manner = (crash.get('manner') or '').lower()
    moves = ' '.join(crash.get('maneuvers', [])).lower()
    if rule == 'rtor.crash':
        return 'right' in moves
    if rule == 'left.protected':
        return 'left' in moves
    return manner == 'angle' or 'pedestrian' in crash.get('modes', [])


def bounds(crashes, rule, months, end, *, injury=False, eligibility_key=None):
    rows = window(crashes, end, months)
    eligible, possible, excluded, screen = [], [], [], []
    for crash in rows:
        severity = crash.get('severity')
        if injury and severity == 'No Injury/PDO':
            excluded.append(crash['id']); continue
        key = eligibility_key or rule
        decision = crash.get('eligibility', {}).get(key)
        if decision == 'eligible' and not crash.get('uncertainMembership') and not crash.get('conflicts') and (not injury or severity in ('Fatal', 'Suspected Serious Injury', 'Suspected Minor Injury', 'Possible Injury')):
            eligible.append(crash['id'])
        elif decision == 'ineligible':
            excluded.append(crash['id']); continue
        else:
            possible.append(crash['id'])
        if screened(crash, rule):
            screen.append(crash['id'])
    return {'months': months, 'start': months_before(end, months).isoformat(), 'endExclusive': end,
            'injuryOnly': injury, 'confirmed': len(eligible), 'possible': len(eligible) + len(possible),
            'screened': len(screen), 'excluded': len(excluded),
            'confirmedIds': eligible, 'unresolvedIds': possible, 'screenedIds': screen, 'excludedIds': excluded}


def count_result(bound, threshold, complete, *, maximum=False):
    lower, upper = bound['confirmed'], bound['possible']
    if maximum:
        status = 'not_met' if lower > threshold else 'met' if complete and upper <= threshold else 'unknown'
    else:
        status = 'met' if lower >= threshold else 'not_met' if complete and upper < threshold else 'unknown'
    return {**bound, 'threshold': threshold, 'comparison': '<=' if maximum else '>=', 'status': status,
            'confirmedMargin': lower - threshold, 'possibleMargin': upper - threshold,
            'screeningThresholdReached': bound['screened'] >= threshold,
            'coverageComplete': complete}


def crash_test(rule, crashes, end, context):
    legs = context.get('leg_count')
    complete = context.get('crash_coverage_complete', False)
    branches = []
    if rule == 'rtor.crash':
        specs = [(12, 4, False)]
    elif rule == 'old_all_way.B':
        specs = [(12, 5, False)]
    elif rule in ('all_way.A', 'minor_stop.crash'):
        if legs not in (3, 4):
            return 'unknown', [], ['leg_count']
        specs = [(12, (4 if legs == 3 else 5) if rule == 'all_way.A' else 3, False),
                 (36, 5 if legs == 3 else 6, False)]
    elif rule == 'signal.7':
        if context.get('rule_profile') == 'utah-2011-study':
            specs = [(12, 5, False)]
        else:
            if legs not in (3, 4):
                return 'unknown', [], ['leg_count']
            specs = [(12, 4 if legs == 3 else 5, False), (12, 3, True),
                     (36, 5 if legs == 3 else 6, False), (36, 4, True)]
            # Reduced tables are an optional alternative, not a forced substitution.
            if context.get('reduction_eligible') is True:
                lanes = context.get('major_lanes')
                if lanes is None:
                    return 'unknown', [], ['major_lanes_for_optional_tables']
                reduced = ([(12, 3 if legs == 3 else 4, False), (12, 3, True),
                            (36, 5 if legs == 3 else 6, False), (36, 4, True)] if lanes == 1 else
                           [(12, 9 if legs == 3 else 10, False), (12, 6, True),
                            (36, 13 if legs == 3 else 16, False), (36, 9, True)])
                specs += reduced
    else:
        raise ValueError('Unknown crash test: ' + rule)
    for months, threshold, injury in specs:
        branches.append(count_result(bounds(crashes, rule, months, end, injury=injury), threshold, complete))
    result = combine([b['status'] for b in branches], 'any')
    missing = []
    if result == 'not_met' and rule == 'signal.7' and context.get('rule_profile') != 'utah-2011-study' and context.get('reduction_eligible') is None:
        result = 'unknown'; missing.append('reduction_eligible')
    if any(b['unresolvedIds'] for b in branches): missing.append('treatment_specific_crash_eligibility')
    if not complete: missing.append('complete_crash_coverage')
    return result, branches, missing


def hourly_pairs(hours, major, minor, count=8, *, complete=False):
    if hours is None:
        return 'unknown'
    if any(not {'hour', 'major', 'minor'} <= h.keys() for h in hours) or len({h['hour'] for h in hours}) != len(hours):
        raise ValueError('Require unique simultaneous hourly pairs')
    met = sum(h['major'] is not None and h['minor'] is not None and h['major'] >= major and h['minor'] >= minor for h in hours)
    if met >= count:
        return 'met'
    return 'unknown' if complete is not True or len(hours) < count or any(h['major'] is None or h['minor'] is None for h in hours) else 'not_met'


def signal_volume(context, fraction=1):
    major, minor = context.get('major_lanes'), context.get('minor_lanes')
    if major is None or minor is None:
        return 'unknown'
    # Table 4C-1, Condition A and Condition B, 100-percent columns.
    a = {(1, 1): (500, 150), (2, 1): (600, 150), (2, 2): (600, 200), (1, 2): (500, 200)}
    b = {(1, 1): (750, 75), (2, 1): (900, 75), (2, 2): (900, 100), (1, 2): (750, 100)}
    key = (min(2, major), min(2, minor))
    factors = [fraction]
    if context.get('reduction_eligible') is True: factors.append(fraction * .7)
    values = []
    for factor in factors:
        values.append(combine([hourly_pairs(context.get('hourly_vehicles'), *(v * factor for v in table[key]), complete=context.get("hourly_coverage_complete")) for table in (a, b)], 'any'))
    result = combine(values, 'any')
    return 'unknown' if result == 'not_met' and context.get('reduction_eligible') is None else result


def crosswalk_points(c):
    def band(value, bands):
        if value is None: return None
        return next(points for upper, points in bands if value <= upper)
    values = {
        'pedestrians': band(c.get('weighted_peak_pedestrians'), [(0,0),(5,2),(10,4),(15,6),(19,10),(math.inf,30)]),
        'gaps': band(c.get('usable_gaps'), [(0,10),(10,5),(30,3),(60,2),(120,1),(math.inf,0)]),
        'transit': c.get('transit_points'), 'landUse': c.get('land_use_points'),
        'distance': band(c.get('crossing_distance_feet'), [(600,0),(1199,4),(math.inf,8)]),
        'crashes': band(c.get('nonmotorized_crashes'), [(0,0),(1,2),(2,5),(math.inf,10)])}
    if values['transit'] not in (None,0,2,5,10) or values['landUse'] not in (None,0,2,4,6,8,10,12):
        raise ValueError('Crosswalk points outside source table')
    return values, sum(values.values()) if all(v is not None for v in values.values()) else None


def treatment_level(c):
    lanes, median, adt, speed = (c.get(k) for k in ('lanes','raised_median','adt','crossing_speed'))
    if lanes is None or lanes < 2 or speed is None or 30 < speed < 35 or 35 < speed < 40:
        return None
    # Reduce only when every feasible Table 3 cell agrees, including overlapping ADT bands.
    bands = (range(4) if adt is None else (1, 2) if adt == 12000 else
             (0 if adt < 9000 else 1 if adt < 12000 else 2 if adt <= 15000 else 3,))
    columns = [3 * band + (0 if speed <= 30 else 1 if speed == 35 else 2) for band in bands]
    indices = ([0] if lanes == 2 else [1] if lanes == 3 else
               [2, 3] if median is None else [2] if median else [3])
    rows = ['CLLCLLCLHCLH','LLLLLLL LHLHH'.replace(' ',''),'LLLLLHLLHHHH','LLHLLHHHHHHH']
    levels = {rows[i][col] for i in indices for col in columns}
    return levels.pop() if len(levels) == 1 else None


@lru_cache(maxsize=16)
def _calendar(end, months):
    """All daily exclusive endpoints with the full window inside five years."""
    floor = months_before(end, 60)
    days = tuple(floor + timedelta(days=i) for i in range((end - floor).days + 1))
    starts = tuple(months_before(day, months) for day in days)
    first = bisect_left(starts, floor)
    return days[first:], starts[first:]


def compare_windows(crashes, key, end, branches, context):
    """Compare numerical branches only. Never promote past results to a current finding."""
    cutoff = date.fromisoformat(end) if isinstance(end, str) else end
    calendar = date(cutoff.year, 1, 1)
    result = []
    for latest in branches:
        if 'threshold' not in latest:
            continue
        months = latest['months']
        maximum = latest['comparison'] == '<='
        rows = crashes
        if key == 'yield.conditions' and maximum:
            rows = [{**r, 'eligibility': {key: 'eligible'}} for r in crashes]

        def at(day):
            if day == cutoff:
                return latest
            counts = bounds(rows, key, months, day.isoformat(), injury=latest['injuryOnly'])
            # Current coverage alone does not certify earlier years.
            return count_result(counts, latest['threshold'], context.get('five_year_coverage_complete', False),
                                maximum=maximum)

        days, starts = _calendar(cutoff, months)
        # Membership changes only just after an event or when the lower bound
        # passes it. Bisect handles repeated Feb 28 starts and Feb 29 cutoffs.
        changes = {0, len(days)-1, len(days)}
        for row in rows:
            for value in row.get('dates', [row.get('date')]):
                if value:
                    event = date.fromisoformat(value)
                    changes.update((bisect_right(days, event), bisect_right(starts, event)))
        indices = sorted(changes)
        spans = []
        for i,j in zip(indices, indices[1:]):
            spans.append(dict(firstEndExclusive=days[i].isoformat(),
                              lastEndExclusive=days[j-1].isoformat(), days=j-i,
                              counts=at(days[i])))
        summary = {}
        for field in ('confirmed', 'screened'):
            if maximum:
                # The yield maximum concerns total events, never an angle-only proxy.
                break
            hits = [s for s in spans if s['counts'][field] >= latest['threshold']]
            summary[field] = dict(
                qualifyingEndpoints=sum(s['days'] for s in hits),
                firstEndExclusive=hits[0]['firstEndExclusive'] if hits else None,
                lastEndExclusive=hits[-1]['lastEndExclusive'] if hits else None)
        result.append(dict(latest=latest, calendar=at(calendar), rolling=spans,
                           rollingSummary=summary))
    return result


def evaluate(rule, crashes, end, context, *, compare_periods=True):
    """Evaluate one rule; component status never silently becomes a full warrant."""
    key = rule['id']; c = context; missing = []; components = []; branches = []; details = {}
    def check(name, value=True, op='eq'):
        if c.get(name) is None: missing.append(name)
        status = test(c.get(name), value, op)
        components.append({'input': name, 'value': c.get(name), 'comparison': op, 'threshold': value, 'status': status})
        return status
    def control_is(*allowed):
        control = c.get('existing_control')
        if control in (None, 'unknown', 'signal-roster'):
            missing.append('existing_control')
            return 'unknown'
        return 'met' if control in allowed else 'not_met'

    if c.get('site_type') == 'intersection' and 'approach' in rule['siteTypes']:
        return {'ruleId':key,'status':'unknown','componentStatus':'unknown','missing':['particular_approach','event_heading_and_phase'],
                'branches':[bounds(crashes,key,12,end)] if key=='rtor.crash' else [],'confidence':'unresolved'}
    if c.get('site_type') == 'intersection' and 'crossing' in rule['siteTypes'] and 'intersection' not in rule['siteTypes']:
        n=sum(bool(set(r.get('modes',[])) & {'pedestrian','bicycle','other-micromobility'}) for r in window(crashes,end,60))
        return {'ruleId':key,'status':'unknown','componentStatus':'unknown','missing':['particular_crossing_and_study_segment',*rule['requiredInputs']],
                'branches':[],'details':{'nearbyNonmotorizedCrashesFiveYears':n,'crashScoreNotEstablished':True},'confidence':'unresolved'}
    if c.get('site_type') not in rule['siteTypes']:
        return {'ruleId': key, 'status': 'not_applicable', 'componentStatus': 'not_applicable', 'missing': [], 'branches': []}
    if key in ('all_way.A', 'minor_stop.crash', 'signal.7', 'rtor.crash', 'old_all_way.B'):
        status, branches, absent = crash_test(key, crashes, end, c); missing.extend(absent)
        if key == 'signal.7':
            volume = c.get('signal_7_volume_met')
            if volume is not None:  # reviewed whole volume worksheet, including alternatives
                vstatus = check('signal_7_volume_met')
            else:
                vehicles = signal_volume(c, .8)
                pedestrians = check('signal_7_pedestrian_met')
                vstatus = combine([vehicles, pedestrians], 'any')
                details.update(vehicleRoute=vehicles, pedestrianRoute=pedestrians)
            if vstatus == 'unknown': missing.append('signal_7_volume_or_pedestrian_worksheet')
            status = combine([status, check('alternatives_trial_failed'), vstatus])
    elif key == 'all_way.D':
        speed = c.get('major_85th_speed'); factor = .7 if speed is not None and speed > 40 else 1
        status = hourly_pairs(c.get('hourly_units'), 300 * factor, 200 * factor, complete=c.get('hourly_coverage_complete'))
        if status == 'not_met' and speed is None: status = 'unknown'; missing.append('major_85th_speed')
        if c.get('hourly_units') is None: missing.append('hourly_units')
        status = combine([status, check('typical_day')])
    elif key == 'yield.conditions':
        controls = c.get('existing_control')
        if controls == 'uncontrolled':
            branch = count_result(bounds(crashes, key, 12, end), 2, c.get('crash_coverage_complete', False))
        elif controls == 'minor-stop':
            # Count reported events, preserving uncertain membership and source conflicts.
            rows=[{**r,'eligibility':{key:'eligible'}} for r in crashes]
            b = bounds(rows, key, 12, end)
            branch = count_result(b, 2, c.get('crash_coverage_complete', False), maximum=True)
        else: branch = {'status':'unknown'}; missing.append('existing_control')
        branches.append(branch)
        status = combine([check('yield_sight'), check('one_lane_no_turn_lanes'), branch['status'],
            combine([check('entering_daily',1800,'lt'),check('entering_peak',140,'lt')],'any'),
            check('angle_degrees',75,'ge'),check('angle_degrees',90,'le'),check('local_local_or_collector')])
    elif key == 'signal.1':
        primary = signal_volume(c)
        combo = combine([signal_volume_condition(c, condition, .8) for condition in ('A','B')] + [check('less_restrictive_remedies_failed')])
        status = combine([combine([primary,combo],'any'),check('typical_day')])
        if primary == 'unknown': missing.extend(['hourly_vehicles','lane_counts_or_reduction'])
    elif key in ('signal.2','signal.4'):
        if key == 'signal.2': status = combine([check('signal_2_curve_hours',4,'ge'),check('typical_day')])
        else: status = combine([combine([check('signal_4_four_hour_curve_hours',4,'ge'),check('signal_4_peak_curve_hours',1,'ge')],'any'),check('pedestrian_remedies_considered'),check('signal_spacing_review')])
    elif key == 'signal.3':
        lanes = c.get('minor_lanes'); legs = c.get('leg_count')
        delay = combine([control_is('minor-stop','stop','all-way-stop'),check('peak_delay_vehicle_hours',4 if lanes == 1 else 5,'ge'),check('peak_minor_vehicles',100 if lanes == 1 else 150,'ge'),check('peak_total_vehicles',650 if legs == 3 else 800,'ge')]) if lanes in (1, 2) and legs and legs >= 3 else 'unknown'
        status = combine([check('unusual_peak'),combine([delay,check('signal_3_curve_hours',1,'ge')],'any'),check('same_peak_hour')])
    elif key == 'signal.5':
        gap = test(c.get('adequate_gaps'), c['evaluation_minutes'], 'lt') if c.get('evaluation_minutes') is not None else 'unknown'
        if gap == 'unknown': missing.extend(['adequate_gaps','evaluation_minutes'])
        status = combine([check('school_crossing_established'),check('school_peak_children',20,'ge'),gap,check('school_signal_remedies_considered'),check('signal_spacing_review')])
    elif key == 'signal.8':
        nonbusiness = c.get('nonbusiness_hourly_entering')
        other = test(sum(v >= 1000 for v in nonbusiness),5) if nonbusiness is not None else 'unknown'
        status = combine([check('major_route_count',2,'ge'),combine([combine([check('weekday_peak_entering',1000,'ge'),check('five_year_signal_projection')]),other],'any')])
    elif key == 'signal.9':
        status = combine([control_is('minor-stop','stop','all-way-stop','yield'),check('rail_distance_feet',140,'le'),check('signal_9_curve_met'),check('rail_alternatives_considered')])
    elif key == 'crosswalk.score':
        points, total = crosswalk_points(c); details = {'points':points,'score':total,'threshold':30}
        if total is None: missing.extend(k for k in rule['requiredInputs'] if c.get(k) is None)
        score_status = ('unknown' if total is None else check('intermediate_score_approved') if 20 <= total < 30
                        else 'met' if total >= 30 else 'not_met')
        status = combine([score_status,check('field_review_passed')]); details['scoreStatus'] = score_status
        if c.get('sight_issue') is True or (c.get('crossing_distance_feet') is not None and c['crossing_distance_feet'] <= 600): details['specialFieldReview'] = True
    elif key == 'crosswalk.treatment':
        level = treatment_level(c) if c.get('existing_control') == 'uncontrolled' else None
        details = {'treatmentLevel':level,'deviceSpecificWarrantsRequired':level == 'H'}
        status = check('crossing_safety_concern') if c.get('existing_control') in ('signal','minor-stop','all-way-stop') else 'met' if level in ('L','H') else check('crossing_safety_concern') if level == 'C' else 'unknown'
        if level is None: missing.extend(k for k in rule['requiredInputs'] if c.get(k) is None)
    elif key == 'school.crossing':
        status = combine([check('snap_route'),check('school_window_children',10,'gt'),combine([check('adt',500,'gt'),check('school_window_vehicles',50,'gt')],'any'),check('school_spacing_compliant'),check('school_sight_compliant')])
    elif key == 'school.speed':
        score = school_speed_points(c); details = {'points':score,'score':sum(score) if None not in score else None}
        threshold = 16 if c.get('urban') is True else 12 if c.get('urban') is False else None
        numeric = test(details['score'],threshold) if threshold is not None else 'unknown'
        ordinary = combine([numeric,check('uncontrolled'),check('school_window_children',10,'gt'),check('adt',500,'ge'),check('school_window_vehicles',50,'ge')])
        alternative = combine([check('elementary'),check('uncontrolled'),check('posted_speed',30,'ge')])
        status = combine([check('school_crossing_qualified'),check('posted_speed',50,'le'),combine([ordinary,alternative,check('school_speed_exception')],'any')])
    elif key == 'school.guard':
        required = combine([check('elementary'),combine([check('reduced_school_speed_zone'),combine([check('signalized'),check('posted_speed',30,'ge')]),check('roundabout')],'any')])
        status = combine([required,check('guard_engineering_need')],'any')
    elif key == 'left.protected':
        status = combine([check('verified_permissive_left_pattern'),check('left_phase_engineering_review')])
    else:
        status = combine([check(field) for field in rule['requiredInputs']])
    if key in ('all_way.D','signal.1','signal.7') and status == 'unknown' and not c.get('hourly_coverage_complete'):
        if key != 'signal.7' or details.get('vehicleRoute') == 'unknown':
            missing.append('hourly_coverage_complete')
    if compare_periods and branches:
        details['crashWindows'] = compare_windows(crashes, key, end, branches, c)
    component = status
    # Applying the cited profile is separate from verifying that the jurisdiction adopted it.
    gates = [check('engineering_review'),check('local_rule_applicable'),check('dated_controls')]
    full = combine([status,*gates])
    if c.get('local_rule_applicable') is None or c.get('dated_controls') is None: full='unknown'
    if c.get('geometry_applicable') is False: full = 'not_applicable'
    elif c.get('geometry_applicable') is not True and full == 'met': full = 'unknown'; missing.append('geometry_applicable')
    return {'ruleId':key,'status':full,'componentStatus':component,'branches':branches,'components':components,
            'missing':sorted(set(missing)),'details':details,
            'confidence':'supported' if full == 'met' else 'conditional' if component == 'met' else 'unresolved' if full == 'unknown' else 'bounded-negative'}


def signal_volume_condition(c, condition, fraction):
    major, minor = c.get('major_lanes'), c.get('minor_lanes')
    if major is None or minor is None: return 'unknown'
    thresholds = {'A': {(1,1):(500,150),(2,1):(600,150),(2,2):(600,200),(1,2):(500,200)},
                  'B': {(1,1):(750,75),(2,1):(900,75),(2,2):(900,100),(1,2):(750,100)}}
    factor = fraction * (.7 if c.get('reduction_eligible') is True else 1)
    result = hourly_pairs(c.get('hourly_vehicles'),*(v * factor for v in thresholds[condition][(min(major,2),min(minor,2))]), complete=c.get("hourly_coverage_complete"))
    return 'unknown' if result == 'not_met' and c.get('reduction_eligible') is None else result


def school_speed_points(c):
    volume_bands = ([(10,0),(20,2),(35,4),(50,6),(65,8),(math.inf,10)] if c.get('urban') is False
                    else [(10,0),(30,2),(50,4),(70,6),(90,8),(math.inf,10)])
    fields = [('gap_minutes',[(1,0),(1.25,2),(1.67,4),(2.5,6),(5,8),(math.inf,10)]),
              ('school_window_children',volume_bands),
              ('speed_85',[(20,0),(25,1),(30,2),(35,3),(40,4),(45,5),(50,0)]),
              ('demand_per_gap',[(1,0),(1.67,2),(2.33,4),(3,6),(math.inf,8)])]
    result = []
    for field,bands in fields:
        value = c.get(field)
        if value is None: result.append(None); continue
        if value < 0: raise ValueError('Negative school measurement')
        gaps={'gap_minutes':[(1.25,1.26),(1.67,1.68),(2.5,2.51)],
              'demand_per_gap':[(1,1.01),(1.67,1.68),(2.33,2.34)],
              'speed_85':[(20,21),(25,26),(30,31),(35,36),(40,41),(45,46)]}
        if any(low < value < high for low,high in gaps.get(field,[])): result.append(None); continue
        if field == 'gap_minutes' and value == 1: result.append(2); continue
        result.append(next((points for upper,points in bands if value <= upper),None))
    return result
