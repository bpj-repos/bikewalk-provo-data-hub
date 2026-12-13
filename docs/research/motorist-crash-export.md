# Provo motorist-only crash export for Streets Watch

> December 13 implementation update. The [private dataset and compatibility rehearsal](../datasets/motorist-only-crashes.md) now exist. Public release and the PSW checkbox remain proposals.

**Design proposal and source review · December 13, 2026**

Build one parallel Hub collection of reported motorist-only crashes. Give Provo Streets Watch (PSW) a separately pinned map layer and an explicit vehicle-type filter. Keep today's active transportation (AT) map as the default. A driver hitting a cyclist stays in AT exactly once, even when the layer is on.

The first deliverable should be a private population comparison. The review below found a historical data gap that would otherwise remove nine years, and two existing definitions of motoring that disagree. This proposal leaves the existing exports, publication workflow, schedule and PSW unchanged.

## Required exclusion of AT crashes

**AT takes precedence for the entire event.** Enforce this in the Hub before creating any motorist-only totals, points, details, summaries, downloads or consumer indexes. A hidden, unlocated or out-of-boundary AT crash is still an AT crash. A PSW filter cannot change that decision.

1. Pin the complete paired AT collection and expand each group into its source identities, including nested Portal observations, prior aliases and reviewed associations. Treat Portal and UDOT state IDs as one namespace. Keep police cases and FARS year/case keys source-qualified. Compare events across the two collections before assigning display IDs.
2. Exclude confirmed overlaps. Hold contested IDs and credible unresolved cross-source matches privately until reviewed. A similar date, rounded point or street alone cannot establish identity. A different opaque map ID cannot establish independence.
3. Check the final event and alias intersections again at export and adoption. Require both to be empty. Block incompatible pairs and verify that the combined distinct count equals the sum of the two filtered counts. Record both pins, exclusion and hold counts, and review outcomes. Keep the identity crosswalk private.
4. Recheck on changes to **either** population, even if the motorist receipt is unchanged. Test a previously motorist-only crash gaining AT evidence. Remove it from every new motorist output before enabling the new pair. Keep prior immutable pairs together, subject to withdrawals.

**Offline check.** The 24,959 potential motorist events shared zero state IDs with the 1,909 distinct state IDs in the full managed AT collection or the 1,350 in PSW map details. All 19 accepted FARS observations were linked to state groups. For the 18 police-only AT groups, a separate [matching screen](../../pipelines/crashes/src/danger_zones/match_review.py) against those motorist Portal candidates returned 13 unresolved and five with contradictory evidence only. No lead established a duplicate. Review those leads and retain the identity limitations before release. Zero state-ID overlap alone cannot prove that every event is distinct.

## Decide what the checkbox means

“Motorist-only” describes people. “Automobile-only” also restricts vehicles. Keep both answers in one release so a label change does not require rebuilding crash identities.

| Proposed scope | Rule after verifying motorist-only participation | In-boundary candidates in this review |
|---|---|---:|
| Motorist-only | Any reported motor vehicle type, including motorcycles, heavy vehicles and single-vehicle crashes | 24,953 |
| Car or truck involved | At least one unit matches the PSW Trends list of passenger cars, wagons, SUVs, pickups, trucks and vans | 24,685 |
| Cars, trucks and vans only | Every unit matches that list, including legacy labels. Hold unknown body types out of this subset | 23,545 |

**Recommendation for the requested checkbox** — use the last row with the label **Include crashes involving only cars, trucks and vans**. Document that SUVs, pickups and heavy trucks qualify. If the intended contrast is all driving versus walking, biking and rolling, use the first row and label it **Include motorist-only crashes**. Keep the middle row for comparison. It includes 1,140 events with another or unknown body type, including cases where the only qualifying unit was parked. A passenger-car-only definition would need a narrower list.

These are diagnostic counts before identity review. Four in-boundary records in all three rows failed corroboration. Holding those four leaves 23,541 in the recommended subset before other checks. A map count reflects reported events, coverage and available locations. It cannot establish risk per trip.

## What produces today's AT data

Reviewed Hub `52beb84` and [PSW `ca663cb5`](https://github.com/bpj-repos/streets.watch/tree/ca663cb503cc21eff45af66ba1f30dc0febfc071). The following products have different inclusion rules.

| Product | Counting unit and current evidence |
|---|---|
| Managed private collection | `incidents-318504075a188ae16a4a` has 1,928 groups, 2,034 observations and 87 reviewed links. This includes records beyond the city and records without usable points. |
| [Annual AT 2.0.1](../../releases/datasets/annual-at-crash-aggregates/2.0.1/) | 1,349 distinct crashes across 2010–2026. Portal city assignment and at least one vehicle take precedence. Without Portal data, UDOT then FARS use the pinned boundary. Police-only groups do not count. Modes can overlap. |
| PSW map | 1,364 groups with a covered point, 559 outside and five unlocated. Base pin `09f7a1cc…` feeds street and time 1.2.10. Joined map pin `6a4b0795…` also references stress 1.1.0. City road companion 1.11.0 is separately bound to the collection and map. |
| Other products | [Historical incident map](../datasets/historical-incident-map.md), [fatal point extract](../datasets/fatal-crashes.md), city comparisons, all-mode [warrant assessments](../datasets/traffic-warrant-assessments.md), Projects annual charts and reviewed concern histories have independent scopes. None supplies the current PSW point collection. |

### Intake and identity

1. [The coordinator](../../scripts/coordinate_crash_update.py) freezes inputs and producer hashes and checkpoints the [guarded updater](../../scripts/update_crashes.py). It can capture a full city workbook, refresh UDOT and City roads, check annual FARS receipts and accept forwarded Provo Police deliveries. Original inputs, matching evidence and prior releases stay private. Unchanged receipts are repeatable. Partial updates, source disappearances and changed parsers require explicit handling.
2. [Portal parsing](../../pipelines/crashes/src/danger_zones/crash_portal.py) validates Crashes, Persons, Vehicles, Rollups and Filters, including headers, scope, duplicate IDs and orphan rows. The [updater](../../pipelines/crashes/src/danger_zones/update_incidents.py) keeps a broad lookup. Normal new city admissions require a pedestrian or cyclist flag or person evidence for walking, cycling or another conveyance. Existing records and reviewed additions have separate paths. County reference receipts aid matching. They do not define the Provo population.
3. Hosted UDOT wins overlapping years, with archive-only years retained. The adapter corrects Utah wall-clock semantics and checks duplicate rows. Portal and UDOT share a state ID namespace. Their join also requires second/minute precision, timestamps within one second, and distance at most 10 m or at most 100 m with matching nonempty road text. [Reconciliation](../../pipelines/crashes/src/danger_zones/incident_updates.py) preserves competing observations, police link evidence and review decisions. Police case numbers have their own namespace and a report time cannot substitute for occurrence.
4. [FARS intake](../../pipelines/crashes/src/danger_zones/fars.py) currently selects nonmotorist cases. Inside-city observations can support a validated match or reviewed admission. Source conflicts, label/code evidence, outcomes and prior accepted links are retained. The corrected Provo scope supersedes the initial backfill. The [annual calculation](../../pipelines/crashes/src/danger_zones/research_reports.py) resolves Portal participant modes first, with flags as fallback, then UDOT and FARS. The map separately combines observations and honors source priority.

### Enrichment, disclosure and adoption

5. [Enrichment](../../pipelines/crashes/src/danger_zones/crash_enrichment.py) normalizes source fields and saves [derived facts](../../pipelines/crashes/src/danger_zones/derived_incidents.py), coverage, evidence and [context](../datasets/crash-darkness-and-school-context.md). The [summary workflow](../operations/crash-updates-and-recovery.md#request-or-backfill-a-summary) assigns one evidence packet per identifiable crash, reviews nine fields and invalidates stale wording. Pending work returns exit 2. Ambiguous identities are reported separately. The [City road stage](../datasets/crash-road-segments.md) follows readiness and produces private enrichment and versioned public assignments.
6. [PSW import](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/scripts/import-crash-stress.py) verifies collection and reviewed-link hashes, tries Portal, UDOT, police then FARS locations against the full boundary, and rounds accepted points to four decimals. Source-qualified prior references preserve 24-hex map IDs. Ambiguous reuse or splitting stops the build. Previous map evidence is audited for missing admissions. The importer minimizes details, applies [readable labels](../datasets/crash-export-values.md), requires reviewed briefs and combines the map with its stress overlay. PSW can carry forward whole omitted factor sections for the same prior map and source identity.
7. This is a two-way build. PSW prepares a base archive first. The Hub derives [street membership](../datasets/crash-street-membership.md) and [local occurrence and indexed record facts](../datasets/crash-occurrence-time.md) against that exact archive. [PSW adoption](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/scripts/crash-update.py) joins those resources and prepares the final archive, field dictionary/index, derived details, prepared summaries and facts, reviewed briefs, road locations and workbook-based Trends companions. The final dataset ID hashes compact map bytes without the ID followed by detail bytes. The compressed archive has its own hash.
8. Receipt review also compares annual outputs and restricted concern fields. The Hub registers approved packages, builds the catalog and complete downloads, then verifies staging and production. PSW seals the adoption, verifies public dependencies, checks before/after hashes under lock and installs the pointer last. Projects adoption, concern transactions and deployed verification are separate. See [operations and recovery](../operations/crash-updates-and-recovery.md#resumable-crash-coordinator).

I reproduced the PSW map/detail hash and archive equality, checked the 1,364 IDs against the field index, derived details, prepared views and nonempty briefs, and verified all listed resource hashes for the pinned street, time, road and stress packages from Git. This review did not run a live refresh or deploy either application.

## What the retained records support

These are offline diagnostics for planning, not release totals. The latest full Provo selection spans January 1, 2010 through December 9, 2026. Only years through 2025 are treated as complete. A selection end date does not demonstrate reporting completeness.

### Historical gap and a testable repair

The existing [motor-vehicle classifier](../../pipelines/crashes/src/danger_zones/motor_vehicle_candidate.py) feeds an [annual 1.0.0 series](../../releases/datasets/annual-motor-vehicle-crashes-without-nonmotorists/1.0.0/) beginning in 2018. It has no point or person export. Its builder replaces overlapping records by state ID in receipt order. A later full export can omit entire factor rows that earlier deliveries supplied.

| Diagnostic on the same 26,659 city IDs | Included | Reported nonmotorist | Unresolved |
|---|---:|---:|---:|
| Existing rule with latest records | 11,155 | 1,344 | 14,160 |
| Same rule with historical Rollups restored in memory | 24,959 | 1,344 | 356 |

- The latest export lacks Rollups for **every 2010–2018 crash**. Missing negative flags alone are the first failure for 14,020 records. The resulting zero admissions for all nine years are a coverage failure. The published 2018 row has 1,838 crashes.
- I verified workbook and parsed-cache checksums across 12 city receipts in managed order. I also re-read the three relevant original workbooks with the validating parser. To repeat privately, use `read_portal(include_all=True, validate=True)` on the city receipts with SHA-256 prefixes `99eedb50` for 2010–2017, `3405efb3` for 2018 and `6fab90ec` for the latest full capture. Resolve full hashes against the pinned manifest.
- All 14,797 earlier IDs matched the latest 2010–2018 records. Occurrence timestamps, coordinates, crash rows and vehicle rows agreed. Person row order changed for 2,922 crashes, but the full person multisets agreed, including multiplicity. On 22 records the earlier parse also identified pedestrian involvement alongside other micromobility. All 22 remain excluded under both parses. Never copy old modes or overwrite newer person rows. Substituting just the missing Rollups and rerunning classification reproduced every historical inclusion, exclusion and hold, including all 1,838 admissions in 2018.
- For production, require the same checks, a wholly absent section and verified source continuity. Record the contributing receipt and rule for each restored section. Recompute factors, intersection, conflicts and summary evidence. Quarantine any mismatch, partial replacement or possible withdrawal. Prefer an explicit newer correction. Keep the AT path unchanged. PSW's existing retention step operates after admission and lacks a prior motorist map, so it cannot solve this loss.

### Reconciliation and remaining uncertainty

Apply the [parked-unit decision](../decisions/parked-vehicle-crash-membership.md). Require recognized driver/passenger roles, consistent vehicle counts, distinct units, person-to-unit links and explicit negative pedestrian and cyclist evidence without contradictory flags. An unlinked unit qualifies only with maneuver 13 and the matching Parked label. This exception accounted for 1,168 included crashes. Include single-vehicle and no-injury events. A reported nonmotorist excludes the event. Hold uncertainty for review.

| Check | Finding and action |
|---|---|
| Remaining participant holds | 227 incomplete links, 70 missing rosters, 51 conflicting harmful events (22–24), seven all-parked and one vehicle-count problem. Keep all 356 out pending review. |
| AT overlap | Zero of the 24,959 candidates had an AT mode in the latest Portal parse or a state ID in the managed AT collection. Apply the full AT exclusion check above before release. |
| UDOT | On the retained normalized receipt `c03250a9…`, 12,945 candidates shared state IDs. 12,941 passed the existing join. Hold the other four as one unresolved event each. Separately, 197 in-boundary UDOT IDs were absent from the workbook, including five with AT flags. Do not assume the remaining 192 have complete motorist rosters. |
| PSW Trends | Reproduced all 17 annual motoring rows from the latest workbook. [Its classifier](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/scripts/extract-crash-mode-counts.py) accepts known motorist roles **or** explicit negative flags and requires a qualifying vehicle. Of 24,986 Trends events, 24,691 met the restored Hub rule and 295 were holds. Another 268 Hub candidates lacked a qualifying Trends body type. Preserve both series and report the differences by year and reason. |
| Geography and density | Six included Portal points fell outside the pinned polygon. No corroborated UDOT fallback brought them inside. The 24,953 inside points occupy only 9,064 distinct rounded positions, with up to 204 at one position. Test coincident-point selection separately from zoom clustering. Distinct crashes can share a point. |

The 1,344 excluded Portal events, 1,349 events in the AT annual series and 1,364 PSW points answer different questions. Subtracting any one of them from all Portal rows would admit uncertain records and miss source and geography differences.

## What to share, adapt or leave out

| Capability | Motorist treatment |
|---|---|
| Source receipts, stable identity, corrections, provenance, review and withdrawal | Share the machinery. Store a separate population decision, evidence, reason, rule version and history. Preserve old pins. A later AT correction must remove the motorist event from the next compatible pair without duplicating it. |
| Crash details and filters | Share local dates, time precision, weekday, rush hour, severity, junction, collision manner, harmful events, vehicle movements, driver factors, weather, surface, lighting, darkness, street and area. Preserve all applicable records and distinguish unavailable, unknown, conflicting, negative and inapplicable values. No inferred fault. |
| Roads and overlays | Share the pinned city boundary, streets, City segment/intersection matcher and road attributes. At most one canonical road assignment per event, multiple named streets allowed. Preserve ambiguous and unmatched points. Bicycle stress may remain a background layer. It measures bicycle conditions, not motorist risk. |
| People and outcomes | Derive driver and passenger injuries, deaths and age bands separately from crash severity. Count affected people separately from events. Retain unknown roles and ages as such. Do not reuse AT injury totals, AT serious/fatal fields, AT age bands by mode or `activeTransportationFatalities` for occupants. Never add death counts from overlapping sources. |
| Children, schools and BYU | The Hub's age-12-or-younger flag covers any person, so retain it when supported. A child passenger is not evidence of a child walking or biking. School pickup/dropoff proximity and darkness remain useful under the same coverage rules. The existing BYU screen can apply to qualifying drivers aged 18–24, never passengers or inferred enrollment. Keep the existing AT age filter scoped to AT. |
| AT-only interpretations | Omit nonmotorist position/action, walking or cycling mode breakdowns, bike-lane participant status, crossing behavior and AT-specific turn or wrong-way findings. A car crash on a street with a bike lane does not meet the bike-lane definition. Mark these capabilities inapplicable. Preserve relevant raw source contradictions privately for review. Do not revive retired event or parking scores or removed school-route overlays. |
| Summaries | Retain the nine-field evidence and review model, revised for occupants, single vehicles, parked units, impacts and injury uncertainty. Use the current short brief limit, evidence invalidation and ambiguous-ID gate. Tens of thousands of brief reviews are a separate workstream. Test structured titles privately. Public parity requires reviewed coverage of every displayed event unless the owner explicitly approves a different motorist policy. |
| Additional sources | Reuse validated UDOT joins. Existing police deliveries and FARS selection cannot establish all-motorist completeness. Audit police intake scope, implement a motorist FARS selector with year-specific role and fatal-outcome tests, and validate matches on independent reviewed cases before enabling them. Keep source availability by year. Admit standalone events only with adequate evidence and review. |
| Other consumers | Provide a reviewed annual comparison, coverage and a reproducible fatal subset. A separate editorial fatal map, automatic concern links, Projects migration, warrant reclassification or changed Trends denominators need their own adoption decisions. Support an optional restricted concern export using verified IDs. PSW still owns concern membership. |

## Delivery plan and acceptance gates

### 1. Prove the population privately

- Add a versioned Hub definition and isolated candidate builder alongside the existing motor-vehicle classifier. Use the same retained receipts and parser fingerprints. Reuse the [all-mode ledger's](../../pipelines/crashes/src/danger_zones/warrant_data.py) source reconciliation checks without inheriting its site boundaries, IDs or treatment decisions. Keep separate active pointers, summary queues, change logs and rollback targets. Never feed the whole lookup into AT admission.
- Freeze the membership, historical repair and vehicle-class rules. Save private evidence for each decision. Show annual counts at each step from input through duplicates, AT exclusions, unresolved identities, class restrictions and location losses. Compare both the frozen 1.0.0 inputs and current Trends. Resolve the four mismatches or explicitly withhold them. Regression-test the 22 mode differences and audit unmatched UDOT, police and federal candidates.
- Require deterministic replay, no duplicate aliases, no overlap with the paired AT release, no unaccounted records and no AT byte changes. Test new receipts, missing rows, source corrections, reordered people, conflicting positive flags, parked units, motorcycles, unknown bodies and reclassification across releases. Never turn uncovered years into zeroes.

### 2. Build a private export and measure a full-size PSW import

Proposed dataset ID `provo-motorist-only-crashes`. Use a versioned root manifest that pins any companion manifests and lists the resources for the complete download. Preserve the existing AT packages. Keep private receipts, identity crosswalks, raw narratives, person and vehicle keys, full coordinates, match candidates and review notes out of every public resource.

| Proposed output | Minimum contract |
|---|---|
| Manifest, dictionary, method and coverage | Schema and rule versions, source periods and limitations, complete-through, exact upstream pins, boundary and road inventory, counts by stage, resource hashes and sizes, reuse terms, checks and predecessor. |
| Annual and geographic views | Full annual table and exact 2018-onward slice, with distinct events and completeness. Map features keyed by stable opaque ID, rounded point, population, vehicle scope, local time and precision, severity, intersection, darkness and applicable context. Include a reasoned crosswalk of counts from annual to mapped scope. |
| Details and briefs | One minimized detail per feature, source-qualified observations, readable sections, approved person/vehicle facts, uncertainty, supporting evidence and reviewed brief. Explicitly review age, time, identifiers and location combinations for this population. Enforce an allowlist and check the field index and downloads for the same disclosures. |
| Spatial and temporal companions | Reuse the AT two-step base snapshot and Hub street/time/fact builders with separate dataset IDs and explicit input pins. Reuse the same street inventory for combined filters. Bind road assignments to the motorist collection, publish map joins only for mapped IDs, and avoid duplicating the stress network. |

Prototype on one recent and one historical year, then replay every year privately. Test complete details and indexes at full scale before committing to a file layout. The [current reader](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/lib/crash-map-dataset.ts) decompresses the archive and prepared views and iterates every feature even for a detail request. The motorist candidate has roughly 18 times the AT point count. Benchmark compressed and expanded bytes, deployment size, cold load, filter latency and memory on phone and desktop. Keep the default request unchanged. Load compact motorist points only on opt-in, with pin-bound detail and field-index partitions by year or ID as measurements warrant.

### 3. Verify a combined view before releasing anything

- PSW should verify and seal an explicit compatible pair of AT and motorist pins. Validate source cutoffs, street inventory, boundary, disjoint memberships and all companion hashes. Preserve AT's 64-hex dataset and 24-hex crash references. Namespace motorist identity generation, persist aliases, reject collisions, and qualify selections by layer. An old URL without the option must remain AT-only.
- Extend [view state](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/lib/crash-map-view.ts), [filtering and markers](https://github.com/bpj-repos/streets.watch/blob/ca663cb503cc21eff45af66ba1f30dc0febfc071/components/crash-map/CrashStressMap.tsx), legend, matching list, details and download together. The current road-user allowlist drops unrecognized values even under All. Use a distinct motorist population and marker. Never tag the driver in an AT crash as an additional motorist event.
- Use a default-off checkbox. Common filters intersect both layers. Selecting an AT road user, AT age band, bike-lane group or AT Trends link restricts results to AT and explains why. Preserve the checkbox preference when returning to All. Report separate counts and a distinct union. Draw AT above motorist clusters, keep all coincident records selectable by keyboard or touch, and prevent dense lists from blocking the map.
- Store the exact motorist pin, scope and selected layer in shared views. Field/value numbers are local to a pin. Translate shared filters through stable concepts and values, preserving same-record, same-person and same-vehicle semantics. Never apply one dictionary's offsets to another. Scope unsupported filters visibly. Missing or withdrawn pins must show unavailable, never silently substitute current data or claim zero matches.
- Verify default-off network and rendering parity, back/forward navigation, old links, on/off counts, marker and list agreement, details, area, street, time, darkness, unknowns, field combinations and downloads. Simulate interrupted loads, mixed releases and failed companion checks. Show AT independently when the optional layer fails. Check Trends, admin views, concern links and Projects for regressions.

### 4. Publish and maintain independently

After review of the precise population, public fields, summaries, source rights and exact manifest, extend [the coordinator](../operations/crash-updates-and-recovery.md#resumable-crash-coordinator) with a separate motorist stage and receipt. Run both Hub test groups and PSW import, type, build, browser and recovery checks. Register immutable packages through the ledger. Use `scripts.build_catalog` for full ZIPs and `scripts.verify_public_catalog` for local, staged and live bytes, hashes and download headers. Follow the [maintainer guide](../operations/maintainer-guide.md).

Verify the public Hub release before PSW applies a sealed pair under lock. Install the pointer last. Verify deployed points, detail samples, indexes, links and downloads against the approved pins. Rehearse no-op replay, interrupted installation and restoration of the last valid pair. A withdrawal must also disable affected archives, downloads, cached indexes and consumer copies. Never roll back to withdrawn bytes.

Only after rehearsal should the existing Monday refresh reuse acquisition for both populations. A pending motorist review must leave AT updates free to proceed. If the new AT pin has no verified partner, leave the optional layer unavailable for that pin until a compatible pair passes. Preserve existing AT summary and verification gates.

**First milestone** — a reproducible private report explaining every population difference, followed by a local two-year PSW compatibility test. Neither requires changing production data or scheduling a new job.
