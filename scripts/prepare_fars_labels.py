"""Extract field titles and value maps from the official FARS SAS packages."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryFile
from zipfile import ZipFile

import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('destination', type=Path)
args = parser.parse_args()
source, dest = args.source, args.destination
base = 'https://static.nhtsa.gov/nhtsa/downloads/FARS'
aux = (source/'Auxiliary_Formats.sas').read_bytes()
formats = {}
result = {'sources': {}, 'years': {}, 'formats': formats}
value = re.compile(r"^\s*([^=\n;]+?)\s*=\s*(?:'((?:[^']|'')*)'|\"((?:[^\"]|\"\")*)\")\s*;?\s*$")
blocks = re.compile(r"\bVALUE\s+(\$?[A-Z0-9_]+)\s*\n(.*?)(?=\b(?:PROC\s+FORMAT|VALUE\s+\$?[A-Z0-9_]+\s*\n|RUN\s*;)|\Z)", re.I | re.S)
for year in range(2010, 2025):
    tables = {}
    for kind, pack in [('SAS','national'), ('AuxiliarySAS','auxiliary')]:
        filename = f'FARS{year}National{kind}.zip'
        path = source / filename
        raw = path.read_bytes()
        result['sources'][filename] = dict(url=f'{base}/{year}/National/{filename}', sha256=hashlib.sha256(raw).hexdigest())
        with ZipFile(path) as archive:
            fmt = aux if pack == 'auxiliary' else archive.read(next(n for n in archive.namelist() if n.lower().endswith('.sas')))
            scope = 'aux' if pack == 'auxiliary' else str(year)
            for name, body in blocks.findall(fmt.decode('latin-1')):
                vals = {}
                for line in body.splitlines():
                    m = value.match(line)
                    if not m:
                        continue
                    key, a, b = m.groups()
                    label = (b if a is None else a).replace("''", "'").replace('""', '"')
                    key = key.strip().strip('"\'')
                    if re.fullmatch(r'-?\d+',key):
                        vals[str(int(key))] = label
                    elif '-' not in key and ',' not in key and key.upper() != 'OTHER':
                        vals[key] = label
                if vals:
                    formats[f'{scope}.{name.upper()}'] = vals
            for member in archive.namelist():
                if not member.lower().endswith('.sas7bdat'):
                    continue
                with TemporaryFile() as stream:
                    stream.write(archive.read(member))
                    stream.seek(0)
                    with pd.read_sas(stream,format='sas7bdat',iterator=True,encoding=None) as data:
                        tables[f'{pack}.{Path(member).stem.lower()}'] = {
                            c.name.upper(): {'title': c.label, **({'format':f'{scope}.{c.format.upper()}'}
                            if c.format not in ('', '$') else {})} for c in data.columns}
    result['years'][str(year)] = tables
result['sources']['Auxiliary_Formats.sas'] = dict(url=f'{base}/Auxiliary_FARS_Files_Formats/Auxiliary_Formats.sas',sha256=hashlib.sha256(aux).hexdigest())
used = {d['format'] for y in result['years'].values() for t in y.values() for d in t.values() if 'format' in d}
result['formats'] = {k:v for k,v in formats.items() if k in used}
dest.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(dest.stat().st_size)
print('Missing format definitions',sorted(used-formats.keys()))
