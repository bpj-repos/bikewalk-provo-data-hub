# Verified data access

Verified December 9, 2026 on the maintainer Mac, repository `/Users/test/dev/bwp-data-hub`. Paths below are relative to that repository unless labeled otherwise. The public read-only path works with Python 3's standard library. Private workbook analysis uses `.venv/bin/python` and `PYTHONPATH=.:pipelines/crashes/src`; this environment's existing reader and dependencies were exercised. Do not install a new analytics stack.

## Public all-mode evidence and geometry

Pinned folder: `releases/datasets/provo-traffic-warrant-assessments/1.1.1/`. Its [live manifest](https://bikewalk-provo-data-hub.vercel.app/datasets/provo-traffic-warrant-assessments/1.1.1/datapackage.json) matched the local bytes on verification. Each resource URL is that manifest's directory plus its `resources[].path`; `hash` is `sha256:…`. The checked local snapshot is the offline fallback. The package's cutoff is **2026-12-01 exclusive**, with provisional recent data. Never substitute an AT-only map for all-mode records.

Run from the repository root:

```sh
python3 -m scripts.mock_study_evidence find 1460 NORTH 1500 WEST --type intersection
python3 -m scripts.mock_study_evidence extract --site provo-city-intersection:f6ca321dee7816c3aa850d47 --end 2026-01-01
```

`find` matches whole words, all terms required. Use the printed names; City junctions usually spell NORTH/SOUTH/EAST/WEST out, while ATSPM names may abbreviate them. Search distinctive tokens first if a full-name search returns none; inspect names and coordinates before selecting. Verified signal lookup: `find 500 Freedom --type intersection` returns `udot-atspm-6610`, named Freedom Blvd (200 W) / 500 North. `--type segment` finds road segments. `extract` accepts repeated `--site` for a corridor and deduplicates crash IDs. Omit `--end` for the pinned cutoff. Dates beyond it are rejected. The output gives site geometry, 12/36/60-month summaries, assigned versus possible records and evidence IDs. These are recorded patterns, not automatic eligible-event counts. The command verifies resource hashes; it never updates a release or evaluates warrants.

| Resource and shape | Fields and meaning |
|---|---|
| `sites.geojson`, FeatureCollection | `features[].id`, `geometry`, `properties.name/siteType/control/legCount/segmentIds/lanes/speedLimit/owner/physicalGeometryId`. WGS84 longitude then latitude. `signal-roster` is a roster match, not historical phasing; unknown control stays unknown. Lane count/leg inference is not a survey. |
| `membership.json`, array | `siteId`, `crashId`, `basis`, `uncertain`. Canonical and nearby context can reference the same event. Never sum all relationships as crashes. |
| `crash-evidence.json`, array | `id`, `stateId`, `date`, `manner`, `severity`, `modes`, `maneuvers`, `light`, `conflicts`, `canonicalSiteId`, `assignmentStatus`. Join membership on `crashId=id`. Empty `modes` means no recorded AT involvement, not a new verified motorist classification. |
| `datapackage.json` | `version`, `asOfExclusive`, `sourcePins`, resources with path/hash/bytes. Record the manifest SHA alongside a saved report. |

For corridor selection, begin with the canonical road name and the two named endpoint junctions. Read the matching LineStrings and retain the connected road chain between those endpoints; a matching number in another street name is insufficient. Use `segmentIds` to find attached junctions, then verify that their Point coordinates fall on the retained chain, including the endpoint junctions. Do not include the remainder of an intersecting street or a nearby parallel road. Retain explicit segment IDs in the report so the union can be repeated. At a bridge or grade-separated crossing, geometric intersection alone does not establish an at-grade conflict. If structured data and prepared inputs do not establish a control type, keep the segment-pattern scope and omit control-specific rules.

Do not use the assessment shards' full warrant conclusions as this procedure's results: that broader engine includes excluded count-dependent rules. Its detailed source coverage is documented in [the dataset contract](../../datasets/traffic-warrant-assessments.md).

## Tested corridor recipe: 500 North, 500–900 West

The verified chain uses the seven `W 500 N` segments below, ordered east to west, and seven junctions (500, 600, 700, 750, 800, 850 and 900 W). Endpoints are (-111.66744683819113, 40.24043099609112) and (-111.67444703180487, 40.240444696325554). All segment coordinates lie in longitude [-111.67444704, -111.66744683], latitude [40.24040, 40.24047]; connected endpoints and junction `segmentIds` were checked. This narrow envelope is specific to this nearly east/west route, not a generic crash buffer. The 800 W junction uses a clustered point between connected vertices. These segment attributes are uniformly two lanes and 25 mph in this pin.

Run this repeatable historical extraction from the repository root, or replace `date(2026, 1, 1)` with `date.fromisoformat(manifest['asOfExclusive'])` for a current pinned-period study. It includes the endpoint junctions' assigned populations; it does not recover the City's original study boundary.

```python
from datetime import date
import json
from scripts.mock_study_evidence import read_package, extract, DEFAULT_PACKAGE
manifest, resources = read_package(DEFAULT_PACKAGE)
segments = ['provo-city:' + x for x in
            ('264180', '264179', '262656', '262657', '262658', '263296', '263297')]
junctions = ['udot-atspm-6443'] + ['provo-city-intersection:' + x for x in (
    'ff1171db60683b9f531fac41', '8cf796ed5f2846d76a790076',
    'daa5eba6d2ee2f2cbabfa75e', '5f63d596b88eabbf0a2d6782',
    'fb2069b38cce314ae9b9be37', 'cbaf4f2e01e0b1e0fd66b952')]
print(json.dumps(extract(manifest, resources, segments + junctions,
                         date(2026, 1, 1)), indent=2))
```

## Exact crash times and additional conditions

Verified private receipt: `private/reviews/2026-12-04-warrant-implementation/receipt.json`. Its `portal`, `udot`, `roads`, `boundary` and `signals` entries each contain a local `path` and `sha256`; all five existed and matched on verification. The receipt pins a complete Provo-filtered all-mode Portal workbook, not a list of AT crashes. Use the existing `checked_input` and `read_portal` functions; private data stay private.

After saving an `extract` result as `private/reviews/YYYY-MM-DD-study/evidence.json`, this recipe joins the selected state IDs to exact source observations:

```python
import json
from pathlib import Path
from danger_zones.warrant_data import checked_input
from danger_zones.crash_portal import read_portal
from danger_zones.crash_labels import export_values
receipt = json.loads(Path('private/reviews/2026-12-04-warrant-implementation/receipt.json').read_text())
rows, filters = read_portal(checked_input(receipt['portal']), include_all=True, validate=True)
selected = json.loads(Path('private/reviews/YYYY-MM-DD-study/evidence.json').read_text())
ids = {c['stateId'] for c in selected['evidence']}
for row in rows:
    if row['sourceRecordId'] in ids:
        crash = export_values('portal.crashes', row['metadata']['crash'])
        print(row['sourceRecordId'], row['observedAt'], row['timePrecision'],
              crash.get('roadwayJunction'), crash.get('weatherCondition'),
              crash.get('roadwaySurfaceCondition'))
```

Replace only the output path. Run using `PYTHONPATH=.:pipelines/crashes/src .venv/bin/python`. `observedAt` is occurrence time with offset; convert to America/Denver when grouping. Use minute/second precision only for hour bins. The workbook has Crashes, Persons, Vehicles, Rollups and Filters sheets. `Crash_ID` joins their one-to-many records; vehicle/person rows are not extra crashes. `metadata.vehicles[].vehicleManeuver_label` describes a maneuver, not heading or signal indication. Preserve source decoding through [the field catalog](../../../data-definitions/crashes/catalog/incident-metadata/fields.yml) and reader. The delivered road `direction` is milepoint direction. It cannot fill the absent vehicle heading.

This private recipe adds time/conditions only; retain the public package's identity and membership selections. It does not make a 35 m circle into an official study boundary. If private access is absent, omit hourly diagnosis and use recorded light plus the public evidence; do not pursue a criterion requiring the missing field. Prepared study cards remain usable offline.

## Required school and bicycle-route context

Run `scripts.mock_study_context` using [the verified pin, schema and temporal/spatial rules](context-and-coverage.md#retrieve-the-context). It reads the existing Safe Routes 1.3.1 package and requires the repository GIS environment. This lookup is required for each new location; images and unprepared plan narratives remain excluded.

## Signals and street attributes

`releases/datasets/provo-intersections/1.1.0/sites.geojson` contains 123 ATSPM roster sites. `properties.siteId/primary/secondary/provider/reportFailed/observedTerminations/reportedPlans` identify sites and short observed reports. Per-controller JSON filenames use the numeric provider identifier. The retained data cover short November 2026 intervals, not all-day schedules. The [signal structure guide](../../../data-definitions/provo-intersections/README.md) gives report endpoint, parameters, phase-event fields and time windows. Use it to identify a signal and describe the observed interval only. No runtime warrant here depends on undocumented phase-to-crossing mapping or detector volumes.

Street attributes in the public site file suffice for basic segment scope. The private receipt's `roads` points to a GeoJSON FeatureCollection of City streets. Source keys used by the producer include `FULLNAME/LABEL/NAME`, `OWNER`, `SPEED_LMT`, `NUM_LANES`; the prepared study cards supply historical classification/control where needed. Use the source record's date, not a present-tense claim that a historical layout remains installed. A non-signal roster match does not establish stop/yield control.

## PSW narratives without media

Public GET endpoints were exercised without cookies:

- `https://provostreets.watch/api/concerns` → `{items:[…]}`; discovery is capped at 50, not an exhaustive spatial search. On verification it returned 44 items.
- `https://provostreets.watch/api/concerns/CONCERN_ID` → concern including `reportIds`.
- `https://provostreets.watch/api/reports/REPORT_ID` → public text and context. Example verified ID: `QcvfSuyrOjJv3eb6B9TV`.

Use a supplied concern/report URL first; otherwise inspect the discovery list's titles, locations and descriptions for the requested place. A citywide concern is not evidence for every intersection. Follow relevant `reportIds`; retain only `id,title,issueType,location,placeLabel,description,occurredAt,occurredText,createdAt,context,status`. Ignore `media`, `sampleMedia`, `hasVideo` and all attachments. Do not fetch them. `createdAt` is submission time, not occurrence time. Missing occurrence time does not justify an hourly claim. A 404 is unavailable, not proof there was no report. Do not use an administrative credential or request one for this screen.

The verified example's public description was present. Optional `context` fields include `directionOrLane`, `typicalTimeWindow`, `recurrence`, `userAction`, `suspectedCause`, `postedSpeedLimit` and `estimatedSpeedBand`; they are reported observations, not calibrated measurements. A source schema is not a guarantee each report fills every field. Apply README's narrative rubric; if no relevant text is available, simply base the study on other admitted evidence. Do not claim an exhaustive absence of reports.

## Prepared official sources and refresh

Prepared-evidence.md is the runtime source for historical diagrams and study narrative insights. Original URLs, page locators and retained checksums make it auditable; validation.md holds outcomes separately. The source inventory covers 94 official City files, not every historical study ever performed. Current online links were rechecked for the selected cases; no new local agency study was commissioned.

Refresh is maintainer work, not an agent's open-ended search during a mock study. Use [the warrant operations guide](../../operations/traffic-warrants.md) for a new all-mode pin. Validate exact schema, coverage and replay before changing this package's default. Prepare new control/movement/sight cards before admitting dependent rules. Keep prior records by date. Broken live access uses verified retained bytes; if neither exists, remove the dependent rule from runtime selection. Preserve published versions and private originals.
