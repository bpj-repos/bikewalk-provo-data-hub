"""Readable values for the FARS source tables, retaining the original codes."""
from functools import cache

from .config import HUB_ROOT
from .util import read_json, sha256_file

DICTIONARY = HUB_ROOT / 'data-definitions/crashes/fars-labels.json'
# These SAS formats label sentinel codes alongside literal measurements and identifiers.
LITERAL_VALUES = {'DEATH_DA', 'DEATH_HR', 'DEATH_MN', 'DEATH_MO', 'DEATH_YR',
                  'DR_ZIP', 'VIN', 'PVIN', 'MILEPT', 'MOD_YEAR', 'PMODYEAR',
                  'LATITUDE', 'LONGITUD', 'RAIL'}
UTAH_CITIES = {'1390': 'Orem', '1560': 'Provo', '1860': 'Springville'}
MANUALS = 'https://static.nhtsa.gov/nhtsa/downloads/FARS/Links%20for%20FARS%20Manuals.pdf'


@cache
def dictionary():
    return read_json(DICTIONARY)


def normalize_code(value):
    try:
        return str(int(value))
    except ValueError:
        return value.strip()


def legacy_model(source, year, row, column, fmt):
    parked = column.startswith('P')
    prefix = 'P' if parked else ''
    code = row.get(prefix + 'MAK_MOD')
    if not code:
        return None
    own_label = row.get(prefix + 'MAK_MODNAME')
    if own_label:
        return own_label
    if not code.isdecimal():
        return code
    formats = source['formats']
    if fmt and (label := formats.get(fmt, {}).get(code)):
        return label
    source_format = source['years'][year].get('national.vehicle', {}).get('MAK_MOD', {}).get('format')
    if source_format and (label := formats.get(source_format, {}).get(code)):
        return label
    # These combined make/model codes were checked in the historical NHTSA listings.
    if int(year) < 2014 and code in {'6041','35047','24001','12481','2404','24005','19421','52037'}:
        return formats['2014.MKMD14F'][code]
    return None


def display_rows(observation):
    source = dictionary()
    year = str(observation['metadata']['year'])
    tables = source['years'].get(year)
    if tables is None:
        raise ValueError('FARS year requires a reviewed field dictionary: ' + year)
    records = {}
    unmapped = set()
    field_names = {}
    value_labels = {}
    for table, rows in observation['metadata']['tables'].items():
        table_fields = tables.get(table, {})
        rendered = []
        for row in rows:
            readable = {}
            for column, value in row.items():
                definition = table_fields.get(column, {})
                if definition.get('title'):
                    field_names.setdefault(table, {})[column] = definition['title']
                fmt = definition.get('format')
                label = row.get(column + 'NAME')
                if column.endswith('ID') and table.startswith('national.vpic'):
                    label = label or row.get(column[:-2])
                if not label and value.strip():
                    if column == 'STATE' and value == '49':
                        label = 'Utah'
                    elif column == 'CITY' and table == 'national.accident':
                        label = UTAH_CITIES.get(value)
                        if label is None:
                            unmapped.add((table, column, value))
                    elif table in ('national.vehicle', 'national.person', 'national.parkwork') and column in ('MAK_MOD', 'PMAK_MOD', 'MODEL', 'PMODEL'):
                        label = legacy_model(source, year, row, column, fmt)
                        if label is None:
                            unmapped.add((table, column, value))
                    elif fmt == 'aux.SBUSCFMT':
                        label = {'1': 'School bus crash', '2': 'Other crash'}.get(value)
                        if label is None:
                            unmapped.add((table, column, value))
                    elif fmt == 'aux.TOWFMT':
                        label = {'1': 'Towed', '2': 'Not towed', '3': 'Not reported', '4': 'Reported as unknown'}.get(value)
                        if label is None:
                            unmapped.add((table, column, value))
                    elif table == 'national.pbtype' and column == 'PEDSNR' and value == '3a':
                        label = 'Pedestrian crossed from the driver’s left inside the crosswalk on the far side of the intersection'
                    elif column == 'COUNTY' and value == '49':
                        label = 'Utah County'
                    elif fmt:
                        label = source['formats'].get(fmt, {}).get(normalize_code(value))
                        if label is None and column not in LITERAL_VALUES:
                            unmapped.add((table, column, value))
                readable[column] = label or (value if value.strip() else None)
                if label:
                    value_labels.setdefault(table, {}).setdefault(column, {})[value] = label
            rendered.append(readable)
        records[table] = {'raw': rows, 'readable': rendered}
    return {'sourceRecordId': observation['sourceRecordId'], 'year': int(year),
            'tables': records, 'unmapped': sorted(unmapped), 'fieldNames': field_names,
            'valueLabels': value_labels, 'manuals': MANUALS, 'dictionarySha256': sha256_file(DICTIONARY)}
