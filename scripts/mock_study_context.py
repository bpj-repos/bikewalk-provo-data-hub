"""Retrieve dated, nearby school-plan context; proximity is not a warrant or route match."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from scripts.mock_study_evidence import DEFAULT_PACKAGE, ROOT, read_package

SCHOOL_PACKAGE = ROOT / 'releases/datasets/safe-routes-to-school/1.3.1'
FILES = ('safe-routes-schools.geojson', 'safe-school-routes.geojson',
         'safe-route-plan-features.geojson', 'safe-route-stress-segments.geojson',
         'safe-route-stress-crossings.geojson')
PROJECT = Transformer.from_crs(4326, 32612, always_xy=True).transform
DISTANCE_METERS = 25  # Discovery tolerance only; never a crash or school-zone boundary.


def read_context_package(folder):
    raw = (folder / 'datapackage.json').read_bytes()
    manifest = json.loads(raw)
    resources = {r['path']: r for r in manifest['resources']}
    layers = {}
    for name in FILES:
        data = (folder / name).read_bytes()
        if 'sha256:' + hashlib.sha256(data).hexdigest() != resources[name]['hash']:
            raise ValueError('Resource checksum mismatch: ' + name)
        layers[name] = json.loads(data)['features']
    return manifest['version'], hashlib.sha256(raw).hexdigest(), layers


def nearby_context(sites, layers, as_of):
    footprints = {f['id']: transform(PROJECT, shape(f['geometry'])) for f in sites}
    if not footprints:
        raise ValueError('Select at least one site')
    planned = {f['properties']['schoolId'] for f in layers['safe-routes-schools.geojson']
               if f['properties'].get('campusStatus') == 'planned'}

    def admitted(feature):
        p = feature['properties']
        return (p.get('approved') is True and p.get('campusStatus') != 'planned'
                and p.get('schoolId') not in planned
                and (not p.get('approvalDate') or p['approvalDate'][:10] <= as_of.isoformat())
                and bool(p.get('sourceRetrievedAt'))
                and p['sourceRetrievedAt'][:10] <= as_of.isoformat())

    def locate(feature):
        geometry = transform(PROJECT, shape(feature['geometry']))
        distances = {key: geom.distance(geometry) for key, geom in footprints.items()}
        hits = {key: round(distance, 2) for key, distance in distances.items()
                if distance <= DISTANCE_METERS}
        if not hits:
            return None
        return {'id': feature['id'], 'properties': feature['properties'],
                'distanceMetersBySite': hits}

    routes = [hit for f in layers['safe-school-routes.geojson'] if admitted(f)
              if (hit := locate(f))]
    route_ids = {f['id'] for f in routes}
    features = [hit for f in layers['safe-route-plan-features.geojson'] if admitted(f)
                if (hit := locate(f))]
    stress = {}
    for name in FILES[3:]:
        stress[name] = [hit for f in layers[name]
                        if f['properties'].get('routeId') in route_ids
                        and (f['properties'].get('sourceDate') or '9999')[:10] <= as_of.isoformat()
                        if (hit := locate(f))]
    school_ids = {f['properties']['schoolId'] for f in routes + features}
    schools = [f for f in layers[FILES[0]]
               if f['properties']['schoolId'] in school_ids and admitted(f)]
    return {'asOf': as_of.isoformat(), 'discoveryDistanceMeters': DISTANCE_METERS,
            'schools': schools, 'routes': routes, 'planFeatures': features,
            'bicycleContext': stress,
            'meaning': 'Dated plan context within 25 m, not confirmed crossing movement, current operation, a hazard finding, or a warrant. Planned-campus and future-snapshot geometry excluded. An empty result is not absence of a school route.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', action='append', required=True)
    parser.add_argument('--as-of', type=date.fromisoformat)
    args = parser.parse_args()
    manifest, evidence = read_package(DEFAULT_PACKAGE)
    sites = {f['id']: f for f in evidence['sites.geojson']['features']}
    if set(args.site) - set(sites):
        parser.error('Use exact site IDs from scripts.mock_study_evidence find')
    version, checksum, layers = read_context_package(SCHOOL_PACKAGE)
    result = nearby_context([sites[s] for s in sorted(set(args.site))], layers,
                            args.as_of or date.fromisoformat(manifest['asOfExclusive']))
    result.update(packageVersion=version, manifestSha256=checksum,
                  sitePackageVersion=manifest['version'])
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
