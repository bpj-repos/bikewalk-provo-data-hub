# Citizen data hub: selected research opportunities

Research date: December 4, 2026. Status: proposals and dated source observations, not implemented datasets or findings about policy outcomes.

## Purpose and user direction

Explore how the BikeWalk Provo Data Hub could serve residents, researchers and officials by refining public records into actionable, reusable data. The proposed scope connects streets, housing, everyday access, land use and long-term public costs to BikeWalk Provo's mission. Strong Towns' priorities provide questions to investigate, not predetermined conclusions: transparent local accounting, incremental housing, safe and productive streets, parking reform and scrutiny of highway expansion. [Strong Towns strategy discussion](https://www.strongtowns.org/podcasts/2025-11-10-stpod-whats-happening-with-strong-towns-strategy-discussion-and-q-a)

From the initial broad inventory, the owner selected these five topics for deeper consideration, in this order. The numbers preserve the original inventory references:

| Original number | Selected topic | Proposed first product |
| --- | --- | --- |
| 15 | Traffic volumes and change over time | Corridor histories connecting volume, street characteristics, safety and projects |
| 18 | Parking supply, rules and land consumption | Downtown facility inventory and a repeatable occupancy-study framework |
| 13 | Transit service and access | Everyday access by time, day and round-trip feasibility |
| 10 | Housing need and affordability | Housing-and-access profiles with explicit statistical uncertainty |
| 5 | Regional transportation investment | Project and funding histories connected to needs and delivery evidence |

The owner requested documentation of these ideas. This document does not select an implementation project, authorize new recurring acquisition, or approve a dataset release.

## Evidence and verification limits

The December 4 exploration read official source pages and inspected selected ArcGIS service schemas and responses, the downloadable UTA GTFS archive, and Census table definitions. Counts below are observations from those queries, not claims of complete geographic coverage or independently verified physical conditions. No checksummed raw-source archive or reproducible acquisition receipt was created for this exploration. Reacquire and preserve dated originals before using these observations as a production baseline.

Source availability does not establish redistribution rights. Each future product needs a source-specific terms/disclosure decision, coverage audit, documented derivations and review under the [ownership contract](../ownership.md). Provider edit dates are not necessarily observation dates. Null, unknown, unavailable and observed zero must remain distinct.

## 15. Traffic volumes and corridor histories

### Sources and observed fields

- [UDOT traffic statistics](https://udot.dev.utah.gov/business/traffic-data/traffic-statistics/) links annual average daily traffic (AADT) histories, truck information, and hourly continuous-count-station volumes by lane.
- The inspected [2024 rounded AADT layer](https://services.arcgis.com/pA2nEVnB6tquxgOW/ArcGIS/rest/services/AADT2024_Rounded/FeatureServer/13) exposes `Station`, `RouteID`, `BeginPoint`, `EndPoint`, `SectionLength`, `DESC_`, annual `AADT1981` through `AADT2024` columns, and year-specific `SUTRK`/`CUTRK` fields. This establishes schema availability, not complete values for every year or that this is the latest available edition. Resolve truck-field definitions and units before deriving quantities; use unrounded source values where available for analysis.
- The Hub's [street/crash association package](../datasets/crash-road-segments.md) preserves reviewed City street attributes, including lanes and speed where supplied. These describe the captured inventory, not necessarily conditions in earlier crash or count years.

### Proposed analyses

| Question | Field use and proposed derivation | Decision or Strong Towns application |
| --- | --- | --- |
| Where has traffic grown, plateaued or declined? | Convert annual columns into section/year rows; calculate multi-period absolute and percentage changes, including a pre-pandemic baseline. | Test growth assumptions used to justify capacity projects. |
| Where might street space accommodate safer uses? | Join AADT sections to reviewed City geometry and available lane/speed attributes; compare roads with similar roles. | Screen candidates for crossings, bicycle facilities, trees or wider sidewalks. |
| Is demand concentrated in a short peak? | Use hourly counts to derive peak-hour share, directional imbalance and weekday/weekend profiles at supported sites. | Investigate smaller operational or access improvements before committing to expansion. |
| What changed after a street project? | Link documented opening dates to stable sections; compare nearby routes and suitable untreated corridors. | Distinguish traffic redistribution from broader changes and evaluate incremental trials. |
| Where do volume and serious harm coincide? | Join compatible years and geography to reviewed crash records, maintaining severity and mode. | Compare similar-volume streets and identify locations needing closer safety investigation. |

Proposed output: one corridor history with source-qualified section identities, annual volume, available hourly profiles, documented street characteristics, crash history and project events. A new reviewed crosswalk would be needed: City segments and UDOT count sections are not interchangeable identities.

Limits: changes in segmentation, station location, estimation methods and missing years can create false trends. AADT per lane is a descriptive screening measure, not a capacity calculation; turning movements, intersections, freight and peak direction remain relevant. Motor-vehicle volume is not pedestrian/bicycle exposure, and nonmotorist crashes divided by AADT do not measure personal risk per walking or cycling trip. Before/after changes alone do not establish project causation. The existing Hub intersection links must not allocate one crash to every approach.

## 18. Parking inventory, use and incremental reuse

### Sources and dated observations

The [City parking page](https://www.provo.gov/273/Parking) links an interactive map backed by the [parking facilities polygon layer](https://gispublicweb.provo.gov/arcgis/rest/services/DevServ/Parking_Mobility/MapServer/1). Inspected fields include `NAME`, `PUBLIC_OR_PRIVATE`, `NUMBER_OF_SPOTS`, `HOURS`, `STRUCTURE_TYPE`, `OTHER_NOTES`, `GlobalID` and geometry.

The December 4 query returned 144 facility records: 115 labeled private and 29 public. Of the hours values, 119 were `Unknown` and one was null. Structure labels include capitalization and wording variants for surface lots, parking garages and underground garages. Some notes describe customer-only parking. These are record counts, not stall totals or a complete citywide census. The public/private map views reference the same layer and must not be ingested as two independent inventories.

### Proposed analyses

| Question | Field use and proposed derivation | Decision or Strong Towns application |
| --- | --- | --- |
| What parking is usable at a particular time? | Normalize capacity, hours and restrictions; calculate walking access from verified entrances. | Distinguish supply problems from hours, restrictions, wayfinding or access problems. |
| How much land is committed to parking? | Validate polygon boundaries and calculate surface-lot area; keep garage footprints separate from floor area. | Identify breaks in walkable blocks and make land-use tradeoffs visible. |
| Could existing facilities share parking? | Compare nearby facilities with complementary permitted hours and use restrictions. | Identify candidates for agreements before adding capacity; verify demand and owner participation separately. |
| What could a small portion of a lot become? | Join parcels, zoning, transit and destinations; test explicit partial-conversion scenarios. | Examine a small building, housing, a path or public space while preserving necessary access and operations. |
| Which facilities fill up, when and how reliably? | Use stable facility IDs and verified capacity to structure repeated occupancy observations. | Produce evidence for management, pricing, shared use or incremental redevelopment. |

Proposed pilot: normalize the downtown inventory, reconcile missing hours and restrictions, and define a repeatable occupancy sample covering different times, weekdays/weekends and relevant events. Public reusable fields should omit staff-editor identifiers and unnecessary personal information.

Scenario comparisons could retain today's arrangement, share a nearby facility, improve the walk from an existing garage, or reuse an edge of a surface lot. Label assumed area, capacity retained and land-use permissions. Do not present hypothetical housing yield or revenue as a feasible development or fiscal forecast.

Limits: capacity does not demonstrate occupancy or surplus. Public does not mean free/unrestricted; private does not mean unavailable to customers. A lot's operating hours do not necessarily establish permission for unrelated users. Validate footprints and entrance locations; remove overlaps before summing area. Parking requirements need separately reviewed, dated zoning/code inputs. Fiscal effects require revenues and service costs, not assessed value alone.

## 13. Transit that supports everyday routines

### Sources and observed fields

The [UTA GTFS feed](https://gtfsfeed.rideuta.com/GTFS.zip) was downloaded and inspected. The retrieved `feed_info.txt` identified version `2026 DEC_20261203`, effective December 6, 2026 through April 10, 2027. It is not the schedule in force on the December 4 research date. See the [GTFS reference](https://gtfs.org/documentation/schedule/reference/) for field semantics.

| File | Observed useful fields |
| --- | --- |
| `stops.txt` | `stop_id`, name, latitude/longitude, `location_type`, `parent_station`, `wheelchair_boarding` |
| `stop_times.txt` | `trip_id`, arrival/departure times, `stop_id`, sequence, pickup/drop-off type, `timepoint` |
| `trips.txt` | `route_id`, `service_id`, `trip_id`, headsign, `direction_id`, `shape_id`, wheelchair/bicycle indicators |
| `calendar.txt`, `calendar_dates.txt` | Weekday flags, service start/end dates, dated additions/removals |
| `routes.txt`, `shapes.txt` | Route names/types and ordered route geometry |
| `transfers.txt` | From/to stops and routes, transfer type; the inspected file has no `min_transfer_time` column |

### Proposed analyses

1. **Useful service by time and day.** Join trips, stop times and calendars to calculate departures, service span and gaps by direction and time window. Compare midday, evening, Saturday and Sunday service. Handle exceptions, pickup restrictions and service-day times beyond midnight.
2. **Round-trip feasibility.** Test an outward trip, a specified activity duration and a return trip for work, shopping, medical visits and civic meetings. Explain the failing constraint when a routine is impossible.
3. **Reachable everyday destinations.** Combine schedules with a validated walking network and destination entrances. Calculate destinations reachable within 30 or 45 minutes across multiple departure times, including walking, waiting and transfers. Thresholds are explicit analytical choices.
4. **Benefits of small connections.** Compare current access with a hypothetical crossing, path or entrance connection. Estimate additional households connected to useful service, without treating them as predicted riders.
5. **Changes in actual scheduled usefulness.** Archive dated feeds and compare departures, service span and reachable destinations across editions, reconciling changed route/stop identifiers.

Proposed consumer experience: “Can I live here with one fewer car?” Show several representative routines and identify long walks, barriers, service gaps, transfers or early last departures. This would show travel possibilities; it would not establish that a household can dispense with a vehicle.

Limits: schedules do not establish reliability, crowding, ridership or total household transportation costs. Unknown accessibility flags must stay unknown. Do not treat route proximity as service quality or combine departures in opposite directions into a misleading frequency. Actual paths, legal crossings and entrances need verification. The existing City road/crash topology is not a validated pedestrian routing network.

## 10. Housing need and affordability in context

### Source dimensions

| Dataset/table | Verified definition | Proposed use |
| --- | --- | --- |
| [ACS B25070](https://api.census.gov/data/2024/acs/acs5/groups/B25070.html) | Gross rent as a percentage of household income, including burden bands and not computed | Counts and rates of rent burden with a declared denominator |
| [ACS B25106](https://api.census.gov/data/2024/acs/acs5/groups/B25106.html) | Tenure, income brackets and housing-cost burden | Compare households in similar income categories |
| [ACS B25044](https://api.census.gov/data/2024/acs/acs5/groups/B25044.html), [B25046](https://api.census.gov/data/2024/acs/acs5/groups/B25046.html) | Vehicles available by tenure; aggregate vehicles by tenure | Zero-vehicle households and vehicle availability |
| [ACS B25031](https://api.census.gov/data/2024/acs/acs5/groups/B25031.html) | Median gross rent by bedroom count | Compare options for different household sizes/needs |
| [ACS B25127](https://api.census.gov/data/2024/acs/acs5/groups/B25127.html) | Tenure by structure age and units in structure | Describe older small multifamily stock and building mix |
| [HUD CHAS](https://www.huduser.gov/portal/datasets/cp.html) and [documentation](https://www.huduser.gov/portal/datasets/cp/CHAS/data_doc_chas.html) | Housing need by tenure, income relative to area median and housing problems/cost burden | Needs at particular income levels and housing-program planning |

The Census definitions inspected were the 2024 ACS five-year tables. HUD's page listed 2019–2023 CHAS as its latest release during this research. Preserve the survey period, geography and definitions for each product; do not silently join unlike vintages as a common-year observation. The CHAS workbook dictionary was located but not parsed in this exploration; exact variable mappings remain future work.

### Proposed analyses

- **Lower rents with poor access:** compare bedroom-specific rents and cost burden with the transit access measures above. Identify places where lower housing costs coincide with limited alternatives to driving.
- **Existing housing near useful service:** locate areas combining relatively lower rents, older small multifamily stock and useful access. These are candidates for closer preservation and incremental-housing investigation, not proof that particular buildings are affordable.
- **Investment where alternatives are limited:** compare zero-vehicle households and burdened areas with safe crossings, service and proposed projects.
- **Housing choices near existing infrastructure:** join building mix and service access to dated zoning rules to investigate whether incremental additions are allowed in well-served places.
- **Family-sized options:** compare two- and three-bedroom rents with school and destination access rather than relying on a single citywide median.

Proposed output: neighborhood housing-and-access profiles that keep cost, income, vehicle availability and access as distinct measures. A scenario calculator could explore assumed changes in vehicle costs, clearly separate from observed household spending.

Limits: retain estimates, margins of error, missing/suppressed values and denominators. Overlapping five-year releases are not independent annual observations. Inflation and geography changes need treatment in comparisons. Do not average neighborhood medians to obtain a citywide median. HUD warns about rounding and recommends published totals/subtotals. Overlaying rent-burden and zero-vehicle percentages does not establish that the same households have both characteristics. Provo's students, household composition and group quarters require careful interpretation. These tables do not directly measure combined housing-and-transportation spending or prove that zoning or transit caused a rent difference.

## 5. Regional transportation investment and delivery

### Sources and observed fields

The [current MAG TIP page](https://magutah.gov/tip/) pointed to the 2027 Transportation Improvement Program on December 4. The [older narrative page](https://magutah.gov/webapps/tip/introduction.html) describes 2026–2030. Resolve and preserve editions before comparison.

| Source | Observed fields | Join/accounting implications |
| --- | --- | --- |
| [Project map layer](https://services2.arcgis.com/EiGeaCDLpVDPqdJ5/arcgis/rest/services/TIP_Projects/FeatureServer/0) | `PIN`, `PIN_DESC`, `PROJ_LOC`, `PROJECT_VALUE`, `CONCEPT_DESC`, `PROJECT_TYPE`, `PROGRAM`, `PRIMARY_CONCEPT`, `STIP_SPONSOR_CD`, `PIN_STATUS_PHASE_DESC`, `PLANNED_CONSTRUCTION_YEAR`, geometry | Candidate project identity, scope, sponsor and schedule; establish value semantics and deduplicate repeated geometries before summing |
| [Funding summary](https://services2.arcgis.com/EiGeaCDLpVDPqdJ5/arcgis/rest/services/TIP_Projects/FeatureServer/1) | `Planning_Fund`, `SUM_TotalPrior`, annual 2027–2030 totals, `SUM_TotalCD`, `SUM_Total` | Aggregated by fund; no project `PIN` for a direct project-level funding join; resolve undocumented category meanings |
| [Transit funding table](https://services2.arcgis.com/EiGeaCDLpVDPqdJ5/arcgis/rest/services/MAG_TIP_Transit_Table/FeatureServer/0) | `Project_ID`, `Description`, `Project_Sponsor`, `Fund`, `Breakdown`, `Prior_Obligation`, annual 2026–2031 fields, `Total` | Check row grain, fund breakdowns, edition and duplication before totaling |
| [Annual obligation report](https://magutah.gov/static/files/transportation/TIP/2025AnnualList_ObligatedProjects.pdf) | Project PIN/status/description, FMIS number, fund, obligations and federal/state/local amounts | Contains positive/negative entries and subtotal rows; reconcile rather than summing every row |

The linked obligation report also contains inconsistent introductory year/region wording. Confirm the actual accounting period and table provenance before publishing derived totals. Old planned years and retained statuses in the GIS likewise need validation rather than automatic interpretation as current delivery delays.

### Proposed analyses

1. **Preservation versus expansion:** review project scope and classify maintenance, added capacity, safety/access repair and mixed projects. Keep unknowns. A widening with sidewalks does not make its entire budget walking investment; component spending needs a supported cost allocation.
2. **Small improvements versus large commitments:** compare project counts, costs and documented outputs; measure funding concentration and examine smaller ready projects remaining unfunded. Add the selection/unfunded lists from [MAG's selection process](https://magutah.gov/tipselection/) before evaluating rejected opportunities.
3. **Needs versus investment:** compare project locations with traffic trends, serious harm, access gaps and household vehicle availability. Treat geographic proximity as screening, not a measure of beneficiaries or benefit.
4. **Promises versus delivery:** preserve successive editions; track cost, scope and schedule changes by reviewed project identities. Verify construction/completion independently. Distinguish nominal price changes, inflation and scope changes.
5. **Outside funding and future local responsibility:** separate documented funding shares and identify the future owner and maintenance responsibility. Lifecycle cost requires asset scope, useful life and unit-cost evidence or explicit scenarios; it is not supplied by a construction award alone.

Proposed output: a transparent project ledger connecting proposals, programmed funding, obligations, actual expenditures where available and delivery evidence. Keep these stages distinct. The TIP is not a complete ledger of all local transportation spending; routine maintenance and local-only projects may require additional city records. Capital investments and recurring transit service should not be compared as equivalent one-time costs.

## Combined products and proposed sequence

| Product | Inputs | Decision supported |
| --- | --- | --- |
| Small street changes with substantial benefits | Traffic + transit + existing crash/street data | Identify crossings, lane-allocation studies and short connections worth closer investigation |
| Housing and useful transit access | Housing + transit + parking, with zoning context | Investigate preservation, incremental housing and parking changes that could reduce transportation burdens |
| Transportation investment accountability | TIP + traffic + housing + transit access | Explain which problems are funded, potential beneficiaries and documented delivery |

The research recommendation is to begin with transit plus housing because the structured sources support repeatable everyday-access measures. Parking offers a bounded local pilot. Traffic plus TIP offers substantial value for evaluating major investments but needs more historical identity and accounting reconciliation. This is a recommendation, not an owner-approved implementation order.

### Candidate next steps

- [ ] Choose one concrete research question and a bounded geography/time period.
- [ ] Capture complete source records and metadata with request parameters, pagination checks, source terms, timestamps and checksums.
- [ ] Audit missingness, vintages, geography, identifiers and units before selecting metrics.
- [ ] Prepare a transit/housing example with several trip routines and visible uncertainty.
- [ ] Reconcile the parking inventory and specify a feasible repeat-observation protocol.
- [ ] Test a UDOT-to-City corridor crosswalk and flag historical splits/merges.
- [ ] Resolve TIP project/value semantics, edition membership and financial row grain against source documents.
- [ ] Define an acceptance check for each proposed measure using independently reviewed examples.

Future shared normalization and measures belong in the Hub; application-specific search, visualizations and editorial framing belong in consumers. New public products would use the existing source intake, reviewed contracts, immutable manifests, complete ZIP generation, publication verification and independent consumer adoption. No new hosted query service is assumed necessary.

## Broader discovery context

The original exploration also identified meeting histories, city capital plans, budgets/actuals, redevelopment commitments, parcel values, zoning, permits, licensed housing/businesses, public land, jobs, pedestrian signals, ADA barriers, schools/destinations, shade/pavement, flood hazards, water use and air quality. These remain secondary candidates, not selected projects in this document.

For meeting search, first evaluate existing coverage: [Provo DocAccess](https://www.provo.gov/m/newsflash/Home/Detail/295) already provides searchable city documents, while [OpenUtah](https://provo.openutah.org/) provides transcripts and issue/development histories. [OpenCity's developer terms](https://opencityrecord.org/developers) restrict bulk reuse/mirroring. A possible distinct contribution is independently verifiable, reusable decision records linked to spending, places and outcomes; it is not assumed that third-party transcripts can be republished. Official recordings, minutes and original documents remain the evidence base.
