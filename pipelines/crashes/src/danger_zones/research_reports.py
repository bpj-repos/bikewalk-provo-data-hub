"""Annual active transportation crash series from a pinned private collection."""
from .incident_conversions import _date

MODE_KEYS=['bike','ped','other']
SEVERITY_LABELS={'1':'No injury','2':'Possible','3':'Minor','4':'Serious','5':'Fatal'}


def crash_modes(observation):
    m=observation['metadata'];types={str(p.get('personType')) for p in m['persons']}
    modes={name for code,name in [('4','bike'),('3','ped'),('5','other')] if code in types}
    if not modes:
        flags=[m['crash'],*m['rollups']]
        if any(r.get('cyclist_involved')=='Y' for r in flags):modes.add('bike')
        if any(r.get('pedestrian_involved')=='Y' for r in flags):modes.add('ped')
    return modes


def crash_report(snapshot, complete_through, city_boundary=None):
    from .incident_updates import flatten
    source_rows = flatten(snapshot).values()
    if not any(o['sourceKey'] == 'nhtsa-fars' for o in source_rows):
        return annual_report(source_rows, complete_through, 'Provo')
    return integrated_report(snapshot, complete_through, city_boundary)


def integrated_report(snapshot, complete_through, boundary):
    from .incident_updates import flatten
    from datetime import date
    from shapely.geometry import Point

    if boundary is None:
        raise ValueError('Integrated annual totals require a pinned Provo boundary')
    selected = {}
    mode_keys = {'bicycle': 'bike', 'pedestrian': 'ped', 'other-micromobility': 'other'}
    for group in snapshot['records']:
        observations = list(flatten({'records': [group]}).values())
        portal = next((o for o in observations if o['sourceKey'] == 'utah-crash-portal'), None)
        state = next((o for o in observations if o['sourceKey'] == 'udot-crashes'), None)
        fars = next((o for o in observations if o['sourceKey'] == 'nhtsa-fars'), None)
        best = portal or state or fars
        if best is None:
            continue
        if portal:
            crash = portal['metadata']['crash']
            if crash['City_Geo'] != 'Provo' or float(crash.get('numberOfVehicles') or 0) < 1:
                continue
        elif best['coordinates'] is None or not boundary.covers(Point(*best['coordinates'])):
            continue
        modes = crash_modes(portal) if portal else set()
        if not modes:
            mode_source = state if state and state.get('modes') else fars
            modes = {mode_keys[m] for m in (mode_source or {}).get('modes', []) if m in mode_keys}
        if not modes:
            continue
        fatalities = group.get('enrichment', {}).get('fatalities')
        severity = ('Fatal' if fatalities and fatalities['total'] else
                    SEVERITY_LABELS.get(str(portal['metadata']['crash'].get('crashSeverity')), 'Unknown') if portal else
                    SEVERITY_LABELS.get(str(state['metadata'].get('CRASH_SEVERITY_ID')), 'Unknown') if state else 'Unknown')
        day = date.fromisoformat(best['observedAt']) if len(best['observedAt']) == 10 else _date(best['observedAt'])
        selected[group['id']] = (day, modes, severity, best.get('timePrecision'), fatalities)
    return accumulate(selected.values(), complete_through, range(2010, complete_through + 1),
                      scope='Distinct managed Provo active transportation crashes from the integrated Utah Crash Portal, UDOT and FARS collection. Portal city assignment has priority. Located state or FARS records without Portal evidence use the pinned Provo boundary.',
                      mode_method='Use recorded Portal modes, then UDOT modes, then FARS modes. Report alternate source classifications alongside the resolved modes. A multimode crash counts once in the total.')



def annual_report(observations, complete_through, city, years=()):
    selected={}
    for o in observations:
        if o['sourceKey']!='utah-crash-portal':continue
        c=o['metadata']['crash']
        if c['City_Geo']!=city or float(c.get('numberOfVehicles') or 0)<1:continue
        modes=crash_modes(o)
        if modes:selected[o['sourceRecordId']]=(o,modes)
    return accumulate(
        ((_date(o['observedAt']), modes, SEVERITY_LABELS.get(str(o['metadata']['crash'].get('crashSeverity')), 'Unknown'),
          o.get('timePrecision'), None) for o, modes in selected.values()), complete_through, years,
        scope=f'State portal crashes classified as {city}, with at least one reported motor vehicle.',
        mode_method='Person type 4 = bicycle, 3 = pedestrian, 5 = other conveyance. Involvement flags are used only when these person types are absent. A crash involving multiple modes appears in multiple mode lines; total counts it once.')


def accumulate(selected, complete_through, years, *, scope, mode_method):
    selected = list(selected)
    years = sorted(set(years) | {d.year for d, *_ in selected})
    output = []
    for year in years:
        annual = {'year':year,'total':0,**{k:0 for k in MODE_KEYS},'months':[0]*12,
                  'hours':[[0]*7 for _ in range(24)],'unknownTime':0,
                  'severity':{k:0 for k in ['Fatal','Serious','Minor','Possible','No injury','Unknown']},
                  'complete':year<=complete_through}
        for day, modes, severity, precision, _ in selected:
            if day.year != year:
                continue
            annual['total'] += 1
            for mode in modes:
                annual[mode] += 1
            annual['months'][day.month-1] += 1
            if precision in {'second','microsecond','minute'}:
                annual['hours'][day.hour][day.weekday()] += 1
            else:
                annual['unknownTime'] += 1
            annual['severity'][severity] += 1
        assert sum(annual['months']) == annual['total'] == sum(annual['severity'].values())
        assert sum(sum(row) for row in annual['hours']) + annual['unknownTime'] == annual['total']
        output.append(annual)
    return {'annual':output,'coverageEnd':max((d.isoformat()[:10] for d,*_ in selected),default=None),
            'completeThrough':complete_through,'sourceUrl':'https://utaps.shinyapps.io/DataPortalAWS/',
            'scope':scope,'modeMethod':mode_method}
