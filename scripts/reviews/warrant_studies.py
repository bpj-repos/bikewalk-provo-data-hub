"""Independently compare pinned crash counts with historical study reports.

This validates counts/configurations, not unobserved headings or correctability.
External acquisition is explicit, retained and separate from the offline replay.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from pyproj import Geod
from danger_zones.crash_portal import read_portal
from danger_zones.update_incidents import udot_observations
from danger_zones.warrant_data import checked_input, facts, sha
from danger_zones.road_segments import encoded

ROOT=Path(__file__).resolve().parents[2]
SERVICE='https://services.arcgis.com/pA2nEVnB6tquxgOW/ArcGIS/rest/services/Utah_Crash_Locations/FeatureServer'


def capture(output):
    output.mkdir(parents=True,exist_ok=False)
    params={'f':'json'}
    with urlopen(SERVICE+'?'+urlencode(params),timeout=30) as r: metadata=json.load(r)
    (output/'service.json').write_bytes(encoded(metadata))
    layers=[l for l in metadata['layers'] if 2019<=int(l['name'].split()[0])<=2024]
    if len(layers)!=6: raise ValueError('Expected all six study years')
    def get(layer):
        url=SERVICE+'/'+str(layer['id'])+'/query'
        query={'f':'json','where':'1=1','geometry':'-112.114,41.106,-112.111,41.109','geometryType':'esriGeometryEnvelope','inSR':4326,
               'spatialRel':'esriSpatialRelIntersects','outFields':'*','returnGeometry':'true','outSR':4326}
        with urlopen(url+'?'+urlencode(query),timeout=30) as r: value=json.load(r)
        if 'error' in value or value.get('exceededTransferLimit'): raise ValueError('Incomplete external query')
        with urlopen(url+'?'+urlencode({**query,'returnIdsOnly':'true'}),timeout=30) as r: ids=json.load(r)
        actual={f['attributes']['OBJECTID'] for f in value['features']}
        if actual!=set(ids.get('objectIds',[])):raise ValueError('External complete-ID mismatch')
        year=layer['name'].split()[0]
        (output/(year+'.json')).write_bytes(encoded({'request':{'url':url,'parameters':query},'response':value,'ids':ids}))
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(get,layers))
    receipt={p.name:sha(p) for p in sorted(output.glob('*.json'))}
    (output/'receipt.json').write_bytes(encoded(receipt))
    return receipt


def run(receipt_path, sites_path, external, output):
    receipt=json.loads(receipt_path.read_bytes())
    portal,_=read_portal(checked_input(receipt['portal']),include_all=True,validate=True)
    udot=udot_observations(checked_input(receipt['udot']))
    populations={'portal':[facts([o]) for o in portal],'udot':[facts([o]) for o in udot],'external-udot':[]}
    pins=json.loads((external/'receipt.json').read_bytes())
    for name,pin in pins.items():
        if sha(external/name)!=pin:raise ValueError('External source changed')
        if name=='service.json':continue
        data=json.loads((external/name).read_bytes())
        for f in data['response']['features']:
            a=f['attributes'];raw=a['crash_datetime']
            stamp=datetime.fromisoformat(raw) if isinstance(raw,str) else datetime.fromtimestamp(raw/1000,ZoneInfo('UTC'))
            populations['external-udot'].append({'stateId':str(a['crash_id']),'date':stamp.astimezone(ZoneInfo('America/Denver')).date().isoformat(),
                 'coordinates':[f['geometry']['x'],f['geometry']['y']],'manner':a['manner_collision_desc'],'severity':a['crash_severity_desc']})
    sites=json.loads(sites_path.read_bytes())['features'];cases=json.loads((ROOT/'data-definitions/traffic-warrants/benchmarks.json').read_bytes())['cases']
    geod=Geod(ellps='WGS84');results=[]
    for case in cases:
        xy=case.get('coordinates')
        if xy is None:
            named=[f for f in sites if frozenset(case['siteName'].split(' / '))<=frozenset(f['properties']['name'].upper().split(' / ')) and f['properties']['siteType']=='intersection']
            if len(named)!=1:raise ValueError('Ambiguous benchmark site: '+case['siteName'])
            xy=named[0]['geometry']['coordinates']
        sensitivity=[];evidence=[]
        for radius in sorted({15,35,60,76.2,case['radiusMeters']}):
            rows=[c for c in populations[case['source']] if case['start']<=c['date']<case['endExclusive'] and geod.inv(*xy,*c['coordinates'])[2]<=radius]
            sensitivity.append({'radiusMeters':radius,'total':len(rows),'angle':sum(c['manner']=='Angle' for c in rows)})
            if radius==case['radiusMeters']: evidence=[{k:c[k] for k in ('stateId','date','manner','severity')} for c in rows]
        selected=next(s for s in sensitivity if s['radiusMeters']==case['radiusMeters'])
        checks=[{'measure':key,'expected':case['expected'+key.title()],'actual':selected[key],'passed':selected[key]==case['expected'+key.title()]} for key in ('total','angle') if 'expected'+key.title() in case]
        results.append({**case,'coordinates':xy,'checks':checks,'sensitivity':sensitivity,'evidence':evidence,
                        'independentCorrectability':'unknown','status':'counts-reproduced' if all(c['passed'] for c in checks) else 'discrepancy'})
    result={'schemaVersion':1,'sourcePins':{'portal':receipt['portal']['sha256'],'udot':receipt['udot']['sha256'],'roads':receipt['roads']['sha256'],'benchmarks':sha(ROOT/'data-definitions/traffic-warrants/benchmarks.json'),'sites':sha(sites_path),'external':sha(external/'receipt.json')},
            'cases':results,'failedChecks':sum(not c['passed'] for r in results for c in r['checks']),
            'claim':'Reproduced counts and coded collision types within declared windows and analytical extents. Does not independently establish correctability, complete warrants or treatment effectiveness.'}
    output.write_bytes(encoded(result));return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    a=s.add_parser('capture');a.add_argument('output',type=Path)
    a=s.add_parser('replay');a.add_argument('receipt',type=Path);a.add_argument('sites',type=Path);a.add_argument('external',type=Path);a.add_argument('output',type=Path)
    args=p.parse_args()
    if args.command=='capture':print(json.dumps(capture(args.output)))
    else:
        r=run(args.receipt,args.sites,args.external,args.output)
        print(json.dumps({'failedChecks':r['failedChecks'],'cases':[{'studyId':c['studyId'],'status':c['status'],'checks':c['checks']} for c in r['cases']]},indent=2))
