"""Release local occurrence weekday and minute for the pinned Streets Watch crash IDs."""
import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo

from scripts.prepare_crash_streets import BASE, compact, digest, pinned_details
from danger_zones.crash_labels import export_display_fields

ZONE = ZoneInfo('America/Denver')
DATASET = 'provo-crash-occurrence-time'


def local_value(raw):
    if re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', raw):
        return datetime.strptime(raw, '%m/%d/%Y').date(), None
    if re.fullmatch(r'\d{4}-\d\d-\d\d', raw):
        return date.fromisoformat(raw), None
    if re.fullmatch(r'\d+/\d+/\d{4} \d+:\d\d:\d\d [AP]M', raw):
        stamp = datetime.strptime(raw, '%m/%d/%Y %I:%M:%S %p')
    elif re.fullmatch(r'\d{4}-\d\d-\d\d \d{1,2}:\d\d:\d\d [AP]M', raw):
        stamp = datetime.strptime(raw, '%Y-%m-%d %I:%M:%S %p')
    elif re.fullmatch(r'\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:\d\d)?', raw):
        stamp = datetime.fromisoformat(re.sub(r'\.([0-9]+)', lambda m: '.' + m[1][:6].ljust(6, '0'), raw).replace('Z', '+00:00'))
    else:
        raise ValueError('Unexpected occurrence date precision or format')
    if stamp.tzinfo:
        stamp = stamp.astimezone(ZONE)
    elif stamp.replace(tzinfo=ZONE).astimezone(timezone.utc).astimezone(ZONE).replace(tzinfo=None) != stamp:
        return stamp.date(), None  # Nonexistent spring-forward clock reading.
    return stamp.date(), stamp.hour * 60 + stamp.minute


def derive(records):
    evidence, days, minutes = [], set(), set()
    state_evidence = any(r['source'] in ('UDOT', 'Utah Crash Data Portal') for r in records)
    for i, record in enumerate(records):
        source = record['source']
        if source not in ('UDOT', 'Utah Crash Data Portal', 'NHTSA FARS') or (source == 'NHTSA FARS' and state_evidence):
            continue
        fields = []
        if source == 'Utah Crash Data Portal':
            # The snapshot formatter can expand a date-only cell to synthetic midnight.
            fields.extend((f['label'], f['value']) for s in record['sections'] for f in s['fields']
                          if f['label'] in ('Crash date', 'Crash dateand time'))
        elif record['dateMeaning'] in ('crash date/time', 'FARS crash local date/time'):
            fields.append(('date', record['date']))
        for field, raw in fields:
            if raw in (None, '', 'Unavailable'):
                continue
            day, minute = local_value(raw)
            days.add(day)
            if minute is not None:
                minutes.add(minute)
            evidence.append(dict(recordIndex=i, source=source, field=field,
                                 localDate=day.isoformat(), localWeekday=day.isoweekday(), localMinuteOfDay=minute))
    if len(days) > 1:
        status = 'date-conflict'
    elif len(minutes) > 1:
        status = 'minute-conflict'
    elif minutes:
        status = 'complete'
    else:
        status = 'date-only' if days else 'no-occurrence-evidence'
    day = next(iter(days)) if len(days) == 1 else None
    return dict(localDate=day.isoformat() if day else None, localYear=day.year if day else None,
                localMonth=day.month if day else None, precision='minute' if status == 'complete' else 'date' if day else None,
                localWeekday=day.isoweekday() if day else None,
                localMinuteOfDay=next(iter(minutes)) if status == 'complete' else None,
                status=status, evidence=evidence)


def record_facts(record):
    """Index the existing public state fields once, retaining source and missingness."""
    if record['source'] not in ('UDOT', 'Utah Crash Data Portal', 'NHTSA FARS'):
        return None
    sections = []
    for section in record['sections']:
        fields = section['fields']
        if record['source'] == 'Utah Crash Data Portal':
            table = ('portal.persons' if re.fullmatch(r'Person \d+', section['title']) else
                     'portal.vehicles' if re.fullmatch(r'Vehicle \d+', section['title']) else
                     'portal.rollups' if section['title'] == 'Recorded involvement and factors' else 'portal.crashes')
            fields = export_display_fields(table, fields)
        sections.append({'title': section['title'], 'values': {f['label'].removesuffix(' label'): f['value'] for f in fields}})
    occurrence = derive([record])
    return {'source': record['source'], 'recordId': record['recordId'], 'occurrence': occurrence,
            'sections': sections,
            'people': [s['values'] for s in sections if re.fullmatch(r'Person \d+', s['title'])],
            'vehicles': [s['values'] for s in sections if re.fullmatch(r'Vehicle \d+', s['title'])]}


def build(snapshot, output, crash_pin=BASE, version="1.0.0"):
    details = pinned_details(snapshot, crash_pin)
    rows = {key: derive(value['records']) for key, value in sorted(details.items())}
    facts = {key: [record_facts(r) for r in value['records']] for key, value in sorted(details.items())}
    coverage = dict(crashes=len(rows), statuses=dict(Counter(row['status'] for row in rows.values())),
                    weekday=sum(r['localWeekday'] is not None for r in rows.values()),
                    minute=sum(r['localMinuteOfDay'] is not None for r in rows.values()))
    manifest = dict(name=DATASET, version=version, title='Provo crash local occurrence time',
                    crashDataset=crash_pin, timezone='America/Denver', weekdayConvention='ISO Monday=1 through Sunday=7',
                    attribution='BikeWalk Provo, Utah Crash Data Portal and UDOT.',
                    reuse='Credit the named sources when reusing these derived fields.', resources=[])
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise ValueError('Use a fresh package directory')
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp)/'package'
        stage.mkdir()
        for name, value in [('occurrence', rows), ('facts', facts), ('coverage', coverage)]:
            raw = compact(value) + b'\n'
            path = name + '.json'
            (stage/path).write_bytes(raw)
            manifest['resources'].append(dict(name=name, path=path, bytes=len(raw), hash='sha256:'+digest(raw)))
        (stage/'datapackage.json').write_bytes(compact(manifest)+b'\n')
        stage.rename(output)
    return coverage


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--crash-pin', default=BASE)
    parser.add_argument('--version', default='1.0.0')
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), indent=2))
