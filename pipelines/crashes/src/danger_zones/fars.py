"""Retain official annual FARS archives and read their Utah active transportation cases."""
from collections import defaultdict
import csv
from datetime import date, datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from .config import PROVO_AREA_BBOX
from .util import read_json, sha256_file, sha256_json, write_json

SOURCE = 'nhtsa-fars'
BASE_URL = 'https://static.nhtsa.gov/nhtsa/downloads/FARS'
FIRST_YEAR = 2010
LAST_VERIFIED_YEAR = 2024
MODES = {'5': 'pedestrian', '6': 'bicycle', '7': 'bicycle', '8': 'other-micromobility'}


def person_mode(year, code):
    if 2020 <= year <= 2021 and code in {'11', '12', '13'}:
        return 'other-micromobility'
    return MODES.get(code)



def archive_url(year, kind):
    return f'{BASE_URL}/{year}/National/FARS{year}National{kind}.zip'


def fetch_archive(root, url, previous, now, *, required):
    headers = {}
    if previous and datetime.fromisoformat(previous['verifiedAt']) > now - timedelta(days=92):
        headers = {'If-None-Match': previous['etag']} if previous.get('etag') else {}
    try:
        response = urlopen(Request(url, headers=headers), timeout=45)
    except HTTPError as error:
        if error.code == 304 and headers:
            return previous
        if error.code == 404 and not required:
            return None
        raise
    with response, TemporaryDirectory(dir=root) as tmp:
        import shutil
        candidate = Path(tmp) / 'archive.zip'
        with candidate.open('wb') as stream:
            shutil.copyfileobj(response, stream)
        digest = sha256_file(candidate)
        destination = root / 'archives' / (digest + '.zip')
        with ZipFile(candidate) as archive:
            if not any(n.lower().endswith('.csv') for n in archive.namelist()) or archive.testzip():
                raise ValueError('Invalid FARS archive: ' + url)
        destination.parent.mkdir(exist_ok=True)
        if not destination.exists():
            candidate.replace(destination)
        elif sha256_file(destination) != digest:
            raise ValueError('Retained FARS archive checksum mismatch')
        return {'url': url, 'sha256': digest, 'etag': response.headers.get('ETag'),
                'lastModified': response.headers.get('Last-Modified'), 'verifiedAt': now.isoformat()}


def refresh_archives(root, *, offline=False):
    """Check for annual and final file changes with an immutable archive cache."""
    root.mkdir(parents=True, exist_ok=True)
    index = root / 'index.json'
    previous = read_json(index)['years'] if index.exists() else {}
    if offline and not previous:
        return None
    now = datetime.now(timezone.utc)
    years = {}
    for year in range(FIRST_YEAR, now.year if not offline else max(map(int, previous)) + 1):
        key = str(year)
        old = previous.get(key, {})
        if offline:
            if not old:
                raise ValueError(f'Missing retained FARS year {year}')
            years[key] = old
            continue
        main = fetch_archive(root, archive_url(year, 'CSV'), old.get('national'), now,
                             required=year <= max(map(int, previous), default=LAST_VERIFIED_YEAR))
        if main is None:
            break
        auxiliary = fetch_archive(root, archive_url(year, 'AuxiliaryCSV'), old.get('auxiliary'), now, required=True)
        years[key] = {'national': main, 'auxiliary': auxiliary}
    for packages in years.values():
        for package in packages.values():
            if sha256_file(root / 'archives' / (package['sha256'] + '.zip')) != package['sha256']:
                raise ValueError('Retained FARS archive checksum mismatch')
    stable = {y: {k: {a: v[a] for a in ('url', 'sha256')} for k, v in p.items()} for y, p in years.items()}
    newest = max(years)
    editions = {y: 'annual' if y == newest else 'final' for y in years}
    digest = sha256_json(stable)
    receipt = root / 'receipts' / (digest + '.json')
    receipt.parent.mkdir(exist_ok=True)
    if not receipt.exists():
        write_json(receipt, {'years': stable, 'editions': editions})
    if not offline:
        write_json(index, {'checkedAt': now.isoformat(), 'years': years})
    return receipt


def read_archive(path, select):
    """Read every case-level table, preserving source columns and repeated rows."""
    tables = {}
    with ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith('.csv'):
                continue
            table = Path(name).stem.lower()
            if table in tables:
                raise ValueError('Duplicate FARS table: ' + table)
            raw = archive.read(name)
            try:
                decoded = raw.decode('utf-8-sig')
            except UnicodeDecodeError:
                try:
                    decoded = raw.decode('cp1252')
                except UnicodeDecodeError:
                    decoded = raw.decode('latin-1')
            rows = csv.reader(StringIO(decoded, newline=''))
            fields = [field.strip().upper() for field in next(rows, [])]
            if 'ST_CASE' not in fields or len(set(fields)) != len(fields):
                raise ValueError('Invalid FARS case table: ' + table)
            selected = []
            key = fields.index('ST_CASE')
            for values in rows:
                if not values:
                    continue
                if len(values) != len(fields):
                    raise ValueError('Malformed FARS row: ' + table)
                if select(values[key].strip()):
                    selected.append(dict(zip(fields, values)))
            tables[table] = selected
    return tables


def coordinates(row):
    try:
        lon, lat = float(row['LONGITUD']), float(row['LATITUDE'])
    except (ValueError, KeyError):
        return None
    return [lon, lat] if -180 <= lon <= 180 and -90 <= lat <= 90 else None


def date_time(row, year):
    day = date(year, int(row['MONTH']), int(row['DAY']))
    if row.get('YEAR', str(year)) != str(year):
        raise ValueError('FARS case appears in the wrong year')
    hour, minute = int(row['HOUR']), int(row['MINUTE'])
    if 0 <= hour < 24 and 0 <= minute < 60:
        stamp = datetime(year, day.month, day.day, hour, minute, tzinfo=ZoneInfo('America/Denver'))
        return stamp.isoformat(), 'minute'
    return day.isoformat(), 'date'


def read_year(year, national, auxiliary):
    tables = read_archive(national, lambda case: re.fullmatch(r'49\d{4}', case) is not None)
    accidents = tables.get('accident', [])
    if not accidents or not tables.get('person') or not tables.get('vehicle'):
        raise ValueError(f'Missing required Utah FARS tables for {year}')
    cases = {row['ST_CASE']: row for row in accidents}
    if len(cases) != len(accidents) or any(row['STATE'] != '49' for row in accidents):
        raise ValueError('Invalid FARS Utah crash identities')
    modes = defaultdict(set)
    people = defaultdict(set)
    for row in tables['person']:
        case = row['ST_CASE']
        person = (row['VEH_NO'], row['PER_NO'])
        if case not in cases or person in people[case]:
            raise ValueError('Invalid FARS person identity')
        people[case].add(person)
        if mode := person_mode(year, row['PER_TYP']):
            modes[case].add(mode)
    west, south, east, north = PROVO_AREA_BBOX
    eligible = {}
    for case, row in cases.items():
        if not modes[case]:
            continue
        point = coordinates(row)
        if point and not (west <= point[0] <= east and south <= point[1] <= north):
            continue
        if not point and row['COUNTY'] != '49':
            continue
        when, precision = date_time(row, year)
        identifier = f'{year}:{case}'
        eligible[case] = {'id': f'{SOURCE}:{identifier}', 'sourceKey': SOURCE,
                          'sourceRecordId': identifier, 'observedAt': when, 'timePrecision': precision,
                          'dateMeaning': 'FARS crash local date/time', 'coordinates': point,
                          'modes': sorted(modes[case]), 'metadata': {'year': year, 'tables': {}}}
    related = {'national': tables, 'auxiliary': read_archive(auxiliary, eligible.__contains__)}
    for pack, tables in related.items():
        for table, rows in tables.items():
            for row in rows:
                if row['ST_CASE'] in eligible:
                    eligible[row['ST_CASE']]['metadata']['tables'].setdefault(f'{pack}.{table}', []).append(row)
    return list(eligible.values())


def read_receipt(path):
    root = path.parent.parent
    observations = []
    for year, packages in sorted(read_json(path)['years'].items()):
        paths = {}
        for kind, package in packages.items():
            archive = root / 'archives' / (package['sha256'] + '.zip')
            if sha256_file(archive) != package['sha256']:
                raise ValueError('Retained FARS archive checksum mismatch')
            paths[kind] = archive
        observations.extend(read_year(int(year), **paths))
    return observations
