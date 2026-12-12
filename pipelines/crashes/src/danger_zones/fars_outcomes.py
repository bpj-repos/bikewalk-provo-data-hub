"""Resolve fatalities with source-qualified person evidence and no additive counts."""
from collections import Counter

from .fars import SOURCE, person_mode

PORTAL_ROLES = {'1':'driver', '2':'passenger', '3':'pedestrian', '4':'bicycle', '5':'other-micromobility'}
FARS_ROLES = {'1':'driver', '2':'passenger'}


def participant_signature(row, *, fars_year=None):
    if fars_year is not None:
        role, age, sex = (FARS_ROLES.get(row['PER_TYP']) or person_mode(fars_year, row['PER_TYP'])), row.get('AGE'), row.get('SEX')
    else:
        role, age, sex = PORTAL_ROLES.get(str(row.get('personType'))), row.get('ageCalculated'), row.get('sex')
    try:
        age = int(age)
    except (ValueError, TypeError):
        return None
    sex = str(sex).strip().upper()
    if fars_year is None:
        sex = {'M':'1', 'F':'2'}.get(sex, sex)
    if not role or not 0 <= age <= 120 or sex not in {'1', '2'} or (fars_year is not None and age == 99):
        return None
    return role, age, sex


def resolved_fatalities(group):
    fars = next((o for o in group['observations'] if o['sourceKey'] == SOURCE), None)
    if fars is None:
        return None
    year = fars['metadata']['year']
    tables = fars['metadata']['tables']
    people = tables['national.person']
    crash = tables['national.accident'][0]
    deaths = [p for p in people if p['INJ_SEV'] == '4']
    if len(deaths) != int(crash['FATALS']):
        raise ValueError('FARS crash and person fatality counts disagree: ' + fars['id'])
    updates = []
    for o in group['observations']:
        portal = o if o['sourceKey'] == 'utah-crash-portal' else o.get('statePortal')
        if not portal:
            continue
        rows = portal['metadata']['persons']
        a = Counter(participant_signature(p, fars_year=year) for p in people)
        b = Counter(participant_signature(p) for p in rows)
        for index, row in enumerate(rows):
            sig = participant_signature(row)
            if sig is None or a[sig] != 1 or b[sig] != 1:
                continue
            person = next(p for p in people if participant_signature(p, fars_year=year) == sig)
            fars_fatal = person['INJ_SEV'] == '4'
            portal_fatal = str(row.get('injuryLevel')) == '5'
            if (fars_fatal or portal_fatal) and person['INJ_SEV'] in {'0', '1', '2', '3', '4', '5'}:
                updates.append({'stateObservationId': portal['id'], 'stateRowIndex': index,
                                'farsVehicleNumber': person['VEH_NO'], 'farsPersonNumber': person['PER_NO'],
                                'stateReportedFatal': portal_fatal, 'resolvedFatal': fars_fatal,
                                'basis': 'unique exact role, age and sex in both sources'})
    return {'source': SOURCE, 'observationId': fars['id'], 'total': len(deaths),
            'activeTransportation': sum(person_mode(year, p['PER_TYP']) is not None for p in deaths), 'personOutcomes': updates}
