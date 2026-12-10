# Required context screen and coverage audit

Added December 9, 2026 after an audit found that the first playbook mentioned school crossings in historical examples but did not routinely query the existing school-plan dataset. This screen runs for every new location before rule selection. It supplies study scope, not extra crashes, traffic counts, or automatic warrants.

## Retrieve the context

From the Hub root, using the existing GIS environment:

```sh
.venv/bin/python -m scripts.mock_study_context --site provo-city-intersection:f6ca321dee7816c3aa850d47
.venv/bin/python -m scripts.mock_study_context --site udot-atspm-6610
```

Repeat `--site` for the same junctions/segments used by the crash extraction. The helper verifies the three all-mode resources and five school-context resources. Default context date is the all-mode pin's cutoff. For a historical replay supply `--as-of YYYY-MM-DD`; geometry acquired after that date is excluded. Use the historical prepared cards for older school context. Do not backdate a 2026 route onto a 2023–2025 crash finding. Contemporary context may instead accompany an explicitly present-day study request with historical crashes.

Source pin: `releases/datasets/safe-routes-to-school/1.3.1/`. [Live manifest](https://bikewalk-provo-data-hub.vercel.app/datasets/safe-routes-to-school/1.3.1/datapackage.json). Resource URLs append the following paths to that directory. Local copies are the offline fallback; manifest resources carry SHA-256 hashes. The source approval/retrieval timestamps belong to individual features, not to crash dates.

| Resource / GeoJSON shape | Keys used and purpose |
|---|---|
| `safe-school-routes.geojson`, LineString/MultiLineString features | Feature `id`; `schoolId`, `schoolName`, `approved`, `approvalDate`, `sourceStatus`, `sourceRetrievedAt`, `evidence`, optional `campusStatus`. Approved mapped walking/biking route context. |
| `safe-route-plan-features.geojson`, Point features | Same provenance plus `featureType`: crosswalk-horizontal/vertical, crossing-guard, traffic-signal, stop, yield, school-bus-loading, student-drop-off-pick-up, hazard-footnote. These are plan symbols, not current field measurements. |
| `safe-routes-schools.geojson`, Point features | School identity/approval/provenance and planned-campus exclusions. A school point is not a verified public entrance. |
| `safe-route-stress-segments.geojson` and `safe-route-stress-crossings.geojson` | `routeId` joins route feature `id`; `schoolId`, `sourceDate`, `matchStatus`, `ridingCondition`, `conditionBasis`, directional `forward/reverse`, bearings, `street/crossStreet`, `planFeatureIds`. Modeled bicycling context only. |

The helper uses EPSG:32612 meters and selects features at most 25 m from the selected site geometry. This is a documented **discovery tolerance**, not a school-zone radius, crash influence area, or proof that a route crosses the road. Every hit has distances keyed to site IDs. It returns each feature once even when several selected sites are near it. Scope remains the originally selected geometry; do not expand to an entire long route merely because part of it is nearby. Parallel routes, grade separations and point offsets mean proximity alone cannot identify a crossing leg. Use a prepared leg identification or explicit relevant narrative to name a movement; otherwise name the junction and school plan.

Only approved, acquired-by-date records are returned. Planned-campus geometry (including Treeside's future campus) is excluded. Archived approved routes retain their `sourceStatus`; do not relabel them current. Stress records must join a returned route and have a usable source date. Missing/undated/unassessed values supply no adverse-condition finding. School approval applies to plan geometry, not the modeled comfort annotation. Geometry gaps do not prove absent routes, sidewalks, crossings or facilities. The [coverage review](../../../releases/datasets/safe-routes-to-school/1.3.1/coverage.md) records campus and school omissions. Neither legal school-zone speed limits nor school bell schedules are supplied.

## Apply fixed scope decisions

| Input found | Required treatment in the mock study |
|---|---|
| Approved route near the requested location | Name the school, route ID and snapshot date in context. If a P1–P7 finding already supports a study, include its school-route interface in the scope. Route presence alone does not establish unsafe conditions or A3. |
| Mapped crosswalk or guard | Identify the plan feature to include in that location's crossing review. Horizontal/vertical are provider symbols, not a defensible compass movement. A guard symbol does not establish current staffing, hours, or a new guard warrant. |
| Bus loading or pickup/dropoff point plus relevant PSW conflict/access narrative | Under P6, include the specific loading interface, walking/biking continuity and visibility. Consider layout/parking/loading changes. Do not infer queue length, capacity, occupancy, or how many kids get in or out of cars. |
| School route plus a specific crossing conflict, sight obstruction or access barrier | Use P1/P2/P3/P6 as applicable and identify the school connection. A3 remains available only with its prepared need/control evidence. Count-free school context can strengthen a study request without claiming a school crossing or speed-zone warrant. |
| Dated matched bicycle context labeled busier/higher | Use as an optional bicycle-comfort scope item at that returned segment/approach, preferably with a P-rule mechanism. Describe it as modeled, never a measured hazard or a pedestrian/child risk rating. No warrant, crash-risk percentage, or exposure inference follows. Calmer does not establish safety. Unrated is not adverse. |
| `hazard-footnote` symbol without its description | Do not invent its hazard or request a treatment from the symbol. Existing PSW text may independently support a rule. |
| Plan stop/yield/signal symbol | Describe mapped control context only. Do not reconstruct sign orientation, historical operation or signal phase from a nearby icon. |
| Report explicitly describes an illegible/obscured/damaged sign, marking or malfunctioning signal at the site | P8 maintenance review: state the reported defect and request inspection/restoration of that named device. This is a supported maintenance concern, not a warrant for a new device. Photo-only reports still fail admission. |

## Why school routes matter in official criteria

[Utah's school-control manual](https://connect.udot.utah.gov/docs/traffic-controls-for-school-zones/), retained November 2015 Revision 2, §7A.02 (printed pp. 731g–731h), treats routes, school crossings, controls, guards and loading areas as parts of school access planning; it also discusses disability access. §7A.03 ties school-zone evaluation to the routing plan. Current [UDOT mapping guidance](https://saferoutes.utah.gov/school-mapping/) explains annual approval/public visibility. These support using the structured plan in scope selection, without proving any installation criterion.

[MUTCD Chapter 2B](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2br1.pdf) §2B.10(04) explicitly mentions school walking routes when selecting which approach receives yield control where the intersecting roads have relatively equal volumes, speeds and other characteristics. Because that comparison needs volumes, this playbook does **not** use the clause to automatically choose a controlled approach. §2B.17(01)(C), Warrant E, permits consideration of pedestrian/bicyclist movements without a stated numerical volume minimum; a route line alone still does not demonstrate the need for all-way stops.

[Signal Warrant 5, §4C.06](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf), requires a schoolchild count and a gap study. It remains excluded. Utah school-crossing and reduced-speed-zone tests also retain their count-dependent prerequisites. The presence of a route is relevant but does not substitute for those tests.

The same Chapter 2B §2B.60(03) has **non-crash-count** grounds for considering no-turn-on-red: deficient sight, conflict-producing geometry/operation, exclusive pedestrian/bicycle phase, conflicting pedestrian/RTOR movements, or problematic skew. P3 may name turn restrictions when the specific mechanism is supported; an explicit PSW report of a turn on red conflicting with a child supports examining that movement, not independently declaring the engineering criterion met. Generic school-route presence, generic right turns, or generic skew alone do not establish these grounds. Exact phase and sight findings still require prepared evidence. Time-limited restrictions are an available option under §2B.60(05), but no school hours are invented.

P8 derives from [MUTCD §1D.10](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part1r1.pdf), maintenance of device function, visibility and legibility. This is an official-guidance extension, not a newly validated Provo warrant. Existing local precedents remain the 1460 N control/signing studies, 100 S/1000 W visibility/parking study, 500 N school-crossing corridor, and Freedom signal/crossing upgrades; no City decision is inferred for a newly retrieved plan symbol.

## Broader audit: included, added or excluded

This audit covers the existing source register, MUTCD right-of-way/turn-control and signal provisions, Utah school controls, FHWA crossing/lighting guidance, published Hub datasets and PSW text fields. It is not an assertion that every conceivable engineering intervention has been catalogued.

| Consideration | Disposition and evidence route |
|---|---|
| School routes, crossings, guards, loading/pickup/dropoff | Added routine hashed lookup and fixed scope rules above. |
| Bicycle route continuity/comfort and approach direction | Added existing school-route annotations as optional context; no new score or count-dependent model run. Citywide stress has more coverage but defaults/ambiguous geometry; no automatic adverse finding from it. |
| Device defects and maintenance | Added P8 from explicit PSW text and §1D.10; source-only maintenance scope, not a numerical warrant. |
| Non-count turn-on-red considerations | Clarified P3 alternatives and §2B.60 grounds above; event-count warrant remains excluded. |
| Parking/vegetation/sight, accessibility, turning conflicts, lighting | Already P2/P3/P4/P6. Use explicit reports or prepared facts. No disability-status inference, ADA-compliance determination or measured visibility from images. |
| Lanes, posted speed, road class/control, intersection layout | Already basic site/prepared attributes. Keep unknowns unknown; posted speed is not operating speed, and a centerline is not crossing width. |
| Curves, grades, winter departures and fixed objects | Already P5 where prepared evidence exists; no new geometry/traction thresholds. |
| Collision direction, time, weather, severity, AT and motor-only patterns | Already structured crash recipes/prepared movement pairs; no modeled heading/phase. |
| Transit stops, parks, senior facilities, trails and general destinations | Can be named when a relevant PSW narrative or prepared card locates the interface under P6. No new citywide feed was verified for a mandatory lookup; no speculative map search or automatic warrant. |
| Construction, temporary traffic control and signal-timing changes | Include only dated prepared facts or explicit PSW conditions; no verified full schedule/design/control-history feed. No temporal inference from present inventory. |
| School bell schedules, legal school zones, sign dimensions, measured sight/illumination, sidewalk completeness, curb ramps | No complete verified structured source in this package. No automatic compliance or absence findings. |
| Rail crossings, signal coordination, capacity/queues, road diets, full crossing treatment matrices | No new admissible full rule: decisive source inputs or count-free evaluation unavailable. Do not revive these as runtime unfinished work. |
| Counts, bike parking and demographic proxies | Counts remain out of scope. Bike-parking candidate is not a released traffic-study criterion; population/land-use proxies do not replace actual movements or exposure. |

The audit adds useful source-backed context without treating every context feature as a reason to change traffic control. A location with only a mapped route and no admitted concern can still return no supported intervention recommendation, while accurately naming its school-route context.
