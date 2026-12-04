"""All-mode source reconciliation and rule-specific spatial evidence membership."""
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
import math
import re
from pathlib import Path
from zoneinfo import ZoneInfo

from shapely import STRtree
from shapely.geometry import Point, shape, mapping
from shapely.ops import transform, unary_union

from .crash_portal import read_portal, state_join_evidence
from .crash_labels import export_values
from .update_incidents import udot_observations
from .road_segments import assign, TO_METERS, TO_WGS84
from .warrant_rules import window

ZONE = ZoneInfo('America/Denver')


def category(value):
    """Explicit label equivalences only; unknown source labels remain unknown."""
    if value is None: return None
    token=str(value).strip().casefold()
    groups={'No Injury/PDO':['no injury','no injury/pdo','no apparent injury','property damage only'],
            'Fatal':['fatal','fatal injury','fatal crash'],
            'Possible Injury':['possible injury'], 'Suspected Minor Injury':['suspected minor injury'],
            'Suspected Serious Injury':['suspected serious injury'],
            'Sideswipe Same Direction':['sideswipe same dir','sideswipe same direction'],
            'Sideswipe Opposite Direction':['sideswipe opp dir','sideswipe opposite direction'],
            'Single Vehicle':['single vehicle','not applicable / single vehicle','not applicable/single vehicle'],
            'Head On':['head on','head on (front-to-front)']}
    return next((key for key,aliases in groups.items() if token in aliases),str(value).strip())


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def checked_input(item):
    path = Path(item['path'])
    if sha(path) != item['sha256']:
        raise ValueError('Input checksum mismatch: ' + str(path))
    return path


def facts(observations):
    portal = next((o for o in observations if o['sourceKey'] == 'utah-crash-portal'), None)
    udot = next((o for o in observations if o['sourceKey'] == 'udot-crashes'), None)
    source = portal or udot
    p = portal['metadata']['crash'] if portal else {}
    u = udot['metadata'] if udot else {}
    display=export_values('portal.crashes',p) if portal else {}
    severity = category(display.get('crashSeverity') or u.get('CRASH_SEVERITY_DESC'))
    date_value = datetime.fromisoformat(source['observedAt']).astimezone(ZONE).date().isoformat()
    return {'stateId':source['sourceRecordId'], 'date':date_value,
            'dates':sorted({datetime.fromisoformat(o['observedAt']).astimezone(ZONE).date().isoformat() for o in observations}),
            'coordinates':source['coordinates'], 'sourceReferences':[{'source':o['sourceKey'],'recordId':o['sourceRecordId']} for o in observations],
            'severity':severity, 'manner':category(display.get('mannerCollision') or u.get('MANNER_COLLISION_DESC')),
            'junction':p.get('roadwayJunction_label') or u.get('ROADWAY_JUNCT_FEATURE_DESC'),
            'modes':sorted(set(m for o in observations for m in o.get('modes',[]))),
            'maneuvers':sorted(set(v['vehicleManeuver_label'] for v in portal['metadata']['vehicles'] if v.get('vehicleManeuver_label'))) if portal else [],
            'light':display.get('lightCondition') or u.get('LIGHT_CONDITION_DESC'),
            'heading':None, 'eventSignalPhase':None, 'eligibility':{}, 'conflicts':[]}


def ledger(receipt):
    portal, filters = read_portal(checked_input(receipt['portal']),include_all=True,allow_county=receipt.get('allowCounty',False),validate=True)
    udot = udot_observations(checked_input(receipt['udot']))
    grouped = defaultdict(list)
    for o in portal + udot: grouped[str(o['sourceRecordId'])].append(o)
    records, public, conflicts = [], [], []
    for identifier, observations in sorted(grouped.items()):
        if len({o['sourceKey'] for o in observations}) != len(observations):
            raise ValueError('Duplicate source identity in all-mode ledger')
        joined = True
        if len(observations) == 2:
            joined = bool(state_join_evidence(next(o for o in observations if o['sourceKey']=='udot-crashes'),
                                             next(o for o in observations if o['sourceKey']=='utah-crash-portal')))
        # Conflicting same-ID observations remain one unresolved event candidate,
        # never two crashes. Its alternate positions contribute only uncertain membership.
        group_id = 'warrant-state:' + identifier
        record = {'id':group_id,'observations':observations}
        f = facts(observations)
        f['id'] = 'crash:' + hashlib.sha256(group_id.encode()).hexdigest()[:24]
        f['alternateCoordinates'] = [o['coordinates'] for o in observations]
        if not joined:
            f['conflicts'] = ['state-identity-time-location']; conflicts.append(f['id'])
        if len(observations) == 2:
            p,u = observations
            p = next(o for o in observations if o['sourceKey']=='utah-crash-portal')
            u = next(o for o in observations if o['sourceKey']=='udot-crashes')
            for label, left, right in [('manner',p['metadata']['crash'].get('mannerCollision_label'),u['metadata'].get('MANNER_COLLISION_DESC')),
                                       ('severity',p['metadata']['crash'].get('crashSeverity_label'),u['metadata'].get('CRASH_SEVERITY_DESC'))]:
                if left and right and category(left).casefold() != category(right).casefold(): f['conflicts'].append(label)
        records.append(record); public.append(f)
    return records,public,{'portalRecords':len(portal),'udotRecords':len(udot),'distinctStateIds':len(records),
                           'identityConflicts':len(conflicts),'fieldConflictRecords':sum(bool(f['conflicts']) for f in public),
                           'portalFilters':filters}


def leg_count(feature, segments):
    point = transform(TO_METERS,shape(feature['geometry'])); angles=[]
    for sid in feature['properties']['segmentIds']:
        line=transform(TO_METERS,shape(segments[sid]['geometry']))
        for part in [line] if line.geom_type=='LineString' else line.geoms:
            loc=part.project(point)
            for step in (-12,12):
                at=max(0,min(part.length,loc+step)); dest=part.interpolate(at)
                if point.distance(dest)<3: continue
                angle=math.degrees(math.atan2(dest.y-point.y,dest.x-point.x))%360
                if not any(abs((angle-old+180)%360-180)<25 for old in angles): angles.append(angle)
    return len(angles) if len(angles) in (3,4) else None


def sites_and_membership(records, crashes, receipt, road_rules):
    roads=json.loads(checked_input(receipt['roads']).read_bytes())
    boundary=json.loads(checked_input(receipt['boundary']).read_bytes())['features'][0]['geometry']
    roster=json.loads(checked_input(receipt['signals']).read_bytes())['features']
    result=assign({'records':records},roads['features'],boundary,road_rules,receipt['roads']['sha256'],roster)
    segments={f['id']:f for f in result['segments.geojson']['features']}
    junctions=result['intersections.geojson']['features']
    sites=[]
    for f in segments.values():
        d=f['properties']['derived']; p=f['properties']['source']
        if not d['eligible']: continue
        sites.append({'type':'Feature','id':f['id'],'geometry':f['geometry'],'properties':{
            'name':p.get('FULLNAME') or p.get('LABEL') or p.get('NAME') or f['id'], 'siteType':'segment',
            'owner':p.get('OWNER') or 'Unknown','segmentIds':[f['id']], 'lengthMeters':d['lengthMeters'],
            'physicalGeometryId':d['physicalGeometryId'],'basis':d['connectivityStatus'],
            'speedLimit':p.get('SPEED_LMT'),'lanes':p.get('NUM_LANES'),'legCount':None,'control':'unknown'}})
    for f in junctions:
        p=f['properties']; owners=sorted({segments[i]['properties']['source'].get('OWNER') or 'Unknown' for i in p['segmentIds']})
        sites.append({'type':'Feature','id':f['id'],'geometry':f['geometry'],'properties':{
            'name':p['name'],'siteType':'intersection','segmentIds':p['segmentIds'],
            'owner':owners[0] if len(owners)==1 else 'Mixed','owners':owners,'basis':p['basis'],
            'legCount':leg_count(f,segments),'legCountBasis':'geometry-inference-needs-review',
            'control':'signal-roster' if p.get('providerSiteId') else 'unknown'}})
    by_crash={c['id']:c for c in crashes}; by_site={f['id']:f for f in sites}
    membership=defaultdict(dict)
    for a in result['assignments.json']:
        c=by_crash[a['crashId']]; c['assignmentStatus']=a['status']
        c['canonicalSiteId']=a['intersectionId'] or a['segmentId']
        c['assignmentReasons']=a['reasons']
        if a['status']=='matched': membership[c['canonicalSiteId']][c['id']]={'crashId':c['id'],'basis':'canonical-road-assignment','uncertain':bool(c['conflicts'])}
        else:
            candidates={v['segmentId'] for v in a['candidates'] if v['eligible']}
            candidates.update(v['intersectionId'] for v in a['intersectionCandidates'])
            for sid in candidates.intersection(by_site): membership[sid][c['id']]={'crashId':c['id'],'basis':'ambiguous-road-assignment','uncertain':True}
    # Rule study extents do not change canonical assignments or allocate a crash
    # to every connected street. Nearby evidence is possible until reviewed.
    points=[]; point_crashes=[]
    for c in crashes:
        for xy in c['alternateCoordinates']:
            points.append(transform(TO_METERS,Point(xy)));point_crashes.append(c['id'])
    tree=STRtree(points)
    for f in sites:
        if f['properties']['siteType']!='intersection':continue
        point=transform(TO_METERS,shape(f['geometry']))
        for i in tree.query(point.buffer(76.2),predicate='intersects'):
            cid=point_crashes[i]
            membership[f['id']].setdefault(cid,{'crashId':cid,'basis':'nearby-250-foot-review-context','uncertain':True})
    return sites,membership,result['coverage.json']


def burden(crashes,end):
    rows=window(crashes,end,36)
    certain=[c for c in rows if not c.get('uncertainMembership') and not c.get('conflicts')]
    counts=Counter(c.get('severity') for c in certain)
    return {'months':36,'crashes':len(certain),'possibleAdditional':len(rows)-len(certain),
            'fatal':counts['Fatal'],'serious':counts['Suspected Serious Injury'],
            'injury':sum(counts[s] for s in ('Fatal','Suspected Serious Injury','Suspected Minor Injury','Possible Injury')),
            'pedestrian':sum('pedestrian' in c['modes'] for c in certain),
            'bicycle':sum('bicycle' in c['modes'] for c in certain),
            'night':sum('dark' in (c.get('light') or '').lower() for c in certain)}


def reviewed_context(evidence,site_id,end):
    context={}; refs={}; eligibility={}
    for item in evidence:
        if item['siteId']!=site_id or not item['validFrom'] <= end < item['validUntil']: continue
        if not item.get('source') or not re.fullmatch(r'[a-f0-9]{64}',item.get('sourceSha256','')) or not item.get('locator'):
            raise ValueError('Every reviewed input needs a source, hash, locator and validity interval')
        if item.get('kind')=='crash-eligibility':
            key=(item['crashId'],item['ruleId'])
            if key in eligibility and eligibility[key]!=item['value']: raise ValueError('Conflicting crash eligibility review')
            if item['value'] not in ('eligible','ineligible','unresolved'): raise ValueError('Bad eligibility value')
            eligibility[key]=item['value']
        else:
            key=item['field']
            if key in context and context[key]!=item['value']: raise ValueError('Conflicting dated evidence')
            context[key]=item['value']; refs[key]={'source':item['source'],'sha256':item['sourceSha256'],'locator':item['locator']}
    return context,refs,eligibility
