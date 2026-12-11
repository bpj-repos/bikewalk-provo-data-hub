"""Immutable, resumable HTTP receipts. Nothing here registers public releases."""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_bytes(encoded(value))
    temp.replace(path)


def immutable(path,value):
    path=Path(path);raw=encoded(value)
    if path.exists():
        if path.read_bytes()!=raw:raise ValueError('Immutable receipt differs; select a new run')
    else:atomic(path,value)


def checked(directory, entry):
    path = Path(directory) / entry['path']
    if not path.resolve().is_relative_to(Path(directory).resolve()):
        raise ValueError('Receipt path escapes retained directory')
    raw = path.read_bytes()
    if sha(raw) != entry['sha256'] or len(raw) != entry['bytes']:
        raise ValueError('Retained bytes changed: ' + str(path))
    return json.loads(raw)


def request(directory, key, url, parameters=None, post=False):
    """A completed request is reused only within the explicitly selected run."""
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    checkpoint = directory / (key + '.receipt.json')
    recipe = dict(url=url, parameters=parameters or {}, method='POST' if post else 'GET')
    if checkpoint.exists():
        entry = read(checkpoint)
        if entry['request'] != recipe:
            raise ValueError('Resume request changed; choose a new run')
        return checked(directory, entry), entry
    target = url if post else url + ('&' if '?' in url else '?') + urlencode(parameters or {})
    data = encoded(parameters) if post else None
    error = None
    for attempt in range(3):
        try:
            req = Request(target, data=data, headers={'User-Agent': 'BikeWalkProvo-DataHub/1.0', 'Content-Type': 'application/json'})
            with urlopen(req, timeout=45) as response:
                raw = response.read()
                metadata = {k: response.headers.get(k) for k in ('ETag', 'Last-Modified', 'Content-Type')}
            value = json.loads(raw)
            if isinstance(value, dict) and 'error' in value:
                raise ValueError('Provider error: ' + str(value['error']))
            break
        except Exception as exc:
            error = exc
            if attempt == 2:
                raise RuntimeError(f'Request failed after 3 attempts: {url}: {error}') from exc
            time.sleep(2 ** attempt)
    path = directory / (sha(raw) + '.json')
    if path.exists() and path.read_bytes() != raw:
        raise ValueError('Immutable raw collision')
    if not path.exists():
        path.write_bytes(raw)
    entry = dict(path=path.name, sha256=sha(raw), bytes=len(raw), request=recipe,
                 retrievedUTC=datetime.now(timezone.utc).isoformat(), response=metadata)
    atomic(checkpoint, entry)
    time.sleep(.15)
    return value, entry


def arcgis(directory, source):
    entries = {}
    metadata, entries['layer'] = request(directory, 'layer', source['endpoint'], {'f': 'json'})
    query = source['endpoint'] + '/query'
    params = dict(where=source.get('where', '1=1'), f='json', returnIdsOnly='true')
    inventory, entries['ids'] = request(directory, 'ids', query, params)
    ids = inventory.get('objectIds')
    if not isinstance(ids, list) or len(ids) != len(set(ids)):
        raise ValueError('Invalid ID inventory')
    oid = inventory['objectIdFieldName']; received = []
    for offset in range(0, len(ids), 100):
        batch = sorted(ids)[offset:offset + 100]
        name = f'page-{offset//100:05d}'
        page, entries[name] = request(directory, name, query, dict(objectIds=','.join(map(str,batch)),
             outFields='*', returnGeometry='true', outSR=4326, f='json'))
        got = [f['attributes'][oid] for f in page.get('features', [])]
        if page.get('exceededTransferLimit') or set(got) != set(batch) or len(got) != len(batch):
            raise ValueError('Incomplete or duplicated page')
        received.extend(got)
    # A second inventory catches changes during paging, without interpreting absence as deletion.
    after, entries['ids-after'] = request(directory, 'ids-after', query, params)
    if set(after.get('objectIds', [])) != set(ids) or len(after.get('objectIds',[]))!=len(ids) or len(received) != len(ids):
        raise ValueError('Provider inventory changed during acquisition')
    return dict(kind='arcgis', entries=entries, complete=True, count=len(ids), objectIdField=oid,
                endpoint=source['endpoint'], where=source.get('where','1=1'))


def verify_source(directory, receipt):
    values = {k: checked(directory, e) for k,e in receipt['entries'].items()}
    if receipt['kind'] == 'arcgis':
        ids = values['ids']['objectIds']; oid = receipt['objectIdField']
        got = [f['attributes'][oid] for k,v in values.items() if k.startswith('page-') for f in v['features']]
        if len(got) != len(set(got)) or set(got) != set(ids) or len(ids) != receipt['count']:
            raise ValueError('Source inventory/page completeness mismatch')
    if not receipt['complete']:
        raise ValueError('Incomplete source receipt')
    return values


def import_snapshot(snapshot, output):
    """Preserve original bytes after validating the canonical research receipt."""
    snapshot, output = Path(snapshot), Path(output)
    original = read(snapshot/'retrieval.json'); sources = {}
    mapping = {'counter-sites':'counter-sites', 'counter-observations':'counter-observations',
               'mag-counter-sites':'mag-counter-sites', 'signal-locations':'signal-locations', 'signal-report':'signal-report'}
    for source, prefix in mapping.items():
        directory = output/source; directory.mkdir(parents=True, exist_ok=True); entries = {}
        for name, old in original['files'].items():
            if not name.startswith(prefix+'/'): continue
            raw = (snapshot/name).read_bytes()
            if sha(raw) != old['sha256']: raise ValueError('Snapshot hash mismatch: '+name)
            dest = directory/(sha(raw)+'.json')
            if dest.exists() and dest.read_bytes()!=raw: raise ValueError('Immutable raw collision')
            if not dest.exists(): dest.write_bytes(raw)
            key = Path(name).stem
            entries[key] = dict(path=dest.name, sha256=sha(raw), bytes=len(raw),
                request=dict(url=old['url'], parameters=old.get('parameters',{}), method=old.get('method','GET')),
                retrievedUTC=old.get('retrievedUTC',original['snapshotDate']), response={}, originalPath=name)
        if source in ('counter-sites','counter-observations','mag-counter-sites'):
            inventory = checked(directory, entries['ids'])
            receipt = dict(kind='arcgis', entries=entries, complete=True, count=len(inventory['objectIds']), objectIdField=inventory['objectIdFieldName'])
        else: receipt = dict(kind='reports', entries=entries, complete=True)
        verify_source(directory, receipt)
        immutable(directory/'source.json',receipt); sources[source] = dict(path=source+'/source.json',sha256=sha(encoded(receipt)))
    result=dict(schemaVersion=1,sources=sources,snapshotDate=original['snapshotDate'])
    immutable(output/'receipt.json',result)
    return result
