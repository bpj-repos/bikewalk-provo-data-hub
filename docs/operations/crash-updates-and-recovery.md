# Private crash updates and recovery

The hub is the routine writer. Run the maintained checkout on current `main`; do not use an old feature checkout against the active workspace. The wrapper verifies that the active collection producer is an ancestor of the running checkout before any acquisition. Historical recovery uses `danger_zones.update_incidents` with an isolated destination. From its root, run these commands with the Python environment for `pipelines/crashes` (on the maintainer host, BikeWalk’s `tools/.venv-maps/bin/python`). A normal run refreshes UDOT. Supply portal workbooks and PD deliveries on receipt, in chronological order. Supply `--offline` to reuse the retained UDOT snapshot.

```sh
python -m scripts.update_crashes --offline
python -m scripts.update_crashes --portal-workbook /private/path/to/city.xlsx --police-input /private/path/to/forward.eml
python -m scripts.update_crashes --offline --reviewed-matches /private/path/to/reviewed-decisions.json
python -m scripts.update_crashes --rollback
```

`private/active/crashes/collection/datastores/combined-incidents.json` identifies the active release. The wrapper applies historical path mappings to the recovered tree. Successive runs and rollback use the same lock. Read the accepted manifest, changes and conflicts after each run. `--json` (also the default) emits one JSON document to stdout; progress goes to stderr. `stages`, `releaseId`, and the checksummed `collection` identify completed work. Exit 1 reports a failed or partially completed run and `blockedStage`; it does not imply intake was rolled back. Exit 2 requires summary review. Exit 0 means ready for consumer preparation, not consumer publication. A repeated receipt with unchanged inputs and policy leaves the pointer intact. On failure use the last verified pin and inspect the failed run before retrying. BikeWalk’s former routine command invokes this hub entry point. Its archived pointer remains available for historical reads.

## Required summary stage

The maintained `scripts.update_crashes` command includes summary preparation after every successful refresh, including an unchanged receipt. It verifies the active collection and prepares one evidence assignment per uniquely identifiable crash missing reviewed wording under `incident-updates/summary-work/RELEASE`. New crashes and summaries invalidated by changed reporting both enter this stage. Existing reviewed wording is retained. Repeated runs preserve drafts for the same release.

Exit code 2 means intake succeeded but the update still needs summary review. The returned `summaryReview` names the release, pending IDs, ambiguous IDs, work directory and apply command. The updating agent must draft and review all nine fields using the [summary workflow](#request-or-backfill-a-summary), then run the supplied apply command. Do not treat preparing assignments as generating or reviewing summaries. No model service is called by the Python importer; the updating agent performs the evidence-based writing and review. An unattended caller must stop and hand off the pending work instead of publishing incomplete prose.

Run `python -m scripts.crash_summaries status` immediately before consumer export/adoption. It exits 2 while uniquely identifiable crashes lack summaries and exits 0 when ready. Ambiguous IDs remain explicitly listed for identity review, without guessed summaries. Limited manual batches can leave exit 2 until the remaining work is applied. Rollback preserves its existing behavior and does not create summary work. Consumers still verify the exact release pin and follow their separate import and publication procedures.

## Recover the cutover pin

The November 7 restricted recovery directory is `private/backups/crashes/2026-11-07-cutover`. Its `crash-recovery.tar.gz` contains 397 files, including the raw acquired inputs, reviewed receipts, the original PD forwards and eight managed releases. Archive SHA-256 is `0a999d43220e42940e2467c2b96b2a7f90c020b49497852aeb041ff871db991f`. The historical incident-map sources are in a second archive inventoried alongside it. Restrict access to authorized data maintainers.

Run the retained verifier from the restricted recovery directory. It checks both archives and inventories against fixed SHA-256 pins, extracts into a new owner-only directory, verifies the eight managed releases and resolves the active pointer locally. The restricted README records the exact checkout and mapping commands.

```sh
python3.11 -IB recover-pins.py /absolute/path/to/new-private-restore
```

From the hub root, replay the recovered state in isolation. Each historical origin maps to the new folder. Include the operational root when restoring a subsequent backup.

```sh
RESTORE_TO=/absolute/path/to/new-private-restore/hub
old=/Users/test/dev/bwp-data-hub/private/crashes
PYTHONPATH=pipelines/crashes/src python -m danger_zones.update_incidents --offline \
  --restore-path /Users/test/Documents/ChatGPT/bikewalk-provo "$RESTORE_TO" \
  --restore-path "$old/pd-forwards-20261107/verified-hub-intake" "$RESTORE_TO" \
  --restore-path "$old/pd-forwards-20261107/address-geocoding-shadow" "$RESTORE_TO" \
  --restore-path "$old/operational-20261107" "$RESTORE_TO"
```

The drill used producer commit `c423d5b`. Verify the cutover collection SHA-256 `88f62505f351db1f966cef5bfd53efed25923b88bc4c58a60a9b9c9f79da1d34` and manifest SHA-256 `88c29c0a44c63245a485a8761f9e308de1ab9e1a6ad021d67ca89e285bb19e08`. The independent operator reproduced all records after rolling back to the predecessor and reapplying the reviewed receipt. Evidence is in `drill-proof.json` and `consumer-proof.json`. The drill used the existing OS account on one machine. Access for a second human and recovery following loss of this machine still require verification.

Before retiring a receipt location, back up the full current operational tree and any additional evidence together with the producer commit, active pin and checksums. Retain earlier backups. Restore the new backup into a fresh restricted folder, repeat the offline run and compare all pinned files before relying on it. This first archive covers the cutover only.

## Consumer checks

Projects adopts the two 1.0.0 annual packages independently. The restored AT series reproduced its nine rows (680 total), and the retained fatalities and incident-map inputs reproduced 17 incidents with 18 deaths and 1,195 mapped features respectively. The incident map uses its historical input pin.

Streets Watch selects existing concern memberships by state ID. From the hub use `python -m danger_zones.concern_details --release RELEASE_DIRECTORY --manifest-sha256 HASH --output NEW_RESTRICTED_FILE` with `PYTHONPATH=pipelines/crashes/src` and `umask 077`. Version 3 includes the seven public field groups. The optional `recordedRoadName` comes from the base Portal crash record’s Road Name or, when absent, the UDOT main road for the same state ID. A unique state ID can also carry the nine plain-text fields of its reviewed summary. Export the complete release so consumers can retire stale or withdrawn summaries when they adopt a later pin.

For the November 15 Portal delivery, 728 existing records lost their entire factor rollup row. The exporter verifies the manifest and collection of the immediately preceding managed release, `incidents-0a9d1f50cdb09a1af145`. It can restore the earlier Portal reading only for the same group and Portal observation in that specific incomplete delivery, when the new rollup row is absent and its derived factor reading is unavailable. Existing readings from other sources remain eligible, including disagreements. The field carries `retainedPortalFactors` with the earlier release ID and manifest checksum. Supply `--retained-factors-release DIRECTORY` if that immutable release lives outside the current release's parent directory. Future deliveries use their own readings. Remove the scoped retention rule if the steward withdraws the historical factor evidence.

For a reviewed state/PD pair it also carries the case number and match basis. Preserve strong, probable, exact-time-and-address and documentary distinctions. Reviewed narratives and original PD records stay private. The Streets Watch [adoption instructions](https://github.com/bpj-repos/streets.watch/blob/main/docs/CONCERN_CRASH_DETAILS.md) cover its separate preview, backup, apply, replay and rollback.

## Review the next state or PD receipt

Run `scripts/update_crashes.py` with the delivered inputs as above. From the hub root, compare the resulting pin with both currently approved annual packages and the exact concern export that Streets Watch last adopted:

```sh
umask 077
PYTHONPATH=pipelines/crashes/src python -B -m scripts.review_crash_receipt \
  private/crashes/NEW_RECEIPT_REVIEW LAST_ADOPTED_DETAILS_JSON DETAILS_SHA256 \
  --case OPEN_PD_CASE_1 --case OPEN_PD_CASE_2
```

Pass the watchlist from the previous restricted review using one `--case` per report. Inspect `comparison.json` for changed years, changed resource bytes, added/removed crashes, all changed consumer fields (including summaries, factors and roads), changed PD references, and the open-case disposition. Release-only identifiers are excluded from semantic field changes. Pass `--map-snapshot VERSION.json.gz` to prepare street, occurrence and record-fact packages with manifest pins in the same receipt review. These are private candidates, not approved publication or adoption. Re-examine candidate evidence for the open reports against new source rows. The watchlist check reports accepted links only. The existing matcher and review tools retain candidates. The generated annual packages are private comparisons under their previous version labels. When publication changes, rebuild with a new version and obtain approval for its pin. Run the Streets Watch importer in preview mode against the generated details file to see which live concerns would change.

On November 7 the receipt check reproduced all nine rows and both complete annual manifests at 1.0.0. The managed release still has four open forwarded PD cases and 127 motor-only cases held for review. The concern export matched its adopted hash and the live preview found zero changed concerns. The restricted report is in `private/reviews/crashes/2026-11-07-receipt-comparison`. The three forwarded messages from the established PD delivery channel were already ingested. The retained older portal workbook is a historical review input, not a new city update.

## Historical Provo portal backfills

Import a historical workbook in a private recovery workspace first. The hub retains the original workbook, field codes and labels. Enrichment converts the values into the shared categories in [the derivation rules](../../data-definitions/crashes/catalog/incident-metadata/derived.yml). The receipt’s coverage describes its own last event. The portal source’s current-through date reflects the latest event among retained receipts of the same scope.

The 2010–2017 backfill uses the driver circumstances, vehicle maneuver and non-motorist location tables in the [Utah crash data dictionary](https://highwaysafety.utah.gov/wp-content/uploads/sites/22/2021/03/Utah-Crash-Report-Data-Dictionary-2021-v8-030121.pdf).

| Field | Source code | Shared category |
|---|---|---|
| Driver contributing circumstance | 1 | Exceeded posted speed limit |
| Driver contributing circumstance | 5 | Unsafe lane change |
| Driver contributing circumstance | 12 | Reckless or aggressive driving |
| Driver contributing circumstance | 18 | Improper passing |
| Vehicle maneuver | 4 | Overtaking or passing |
| Non-motorist location | 9 | Median/island |

The historical combined driver code 12 cannot distinguish the newer codes 22 and 23. Keep its combined meaning. Historical island code 9 fits the broader location category used for code 7.

The isolated November 9 rehearsal added 651 distinct crashes, including 11 requiring these mappings. Compare every recent annual row with the approved package, verify prior reviewed links and field values, then repeat the receipt and check for the same release and pointer. The retained private comparison is in `private/candidates/2026-11-09-historical-crash-merge`.

The active private release now includes the verified archive. For an independent non-motorist release, run `scripts.prepare_crash_releases MANIFEST SHA OUTPUT --at-version VERSION --complete-through YEAR` as a Python module. Check the recent subset against the same years in the full CSV. Version 1.1.0 includes `annual.csv` from 2010 and `annual-from-2018.csv` for consumers excluding the historical archive.

On November 9, 2026 the active updater reproduced the isolated release identity, adding 651 groups for a total of 1,790. Hub release commit `c5188db` published 1.1.0 with manifest SHA-256 `cc215368c2041c2ed591e4eb014493d710e639a5e32dccf6f8811ed044b0fcf2`. All 113 public files verified on staging and the production alias. Hub deployment `dpl_FYt4SErhRTLhoWdtU3r6QwQum1LC` followed `dpl_EUHueyzgZub8YnG7ZtvgknjaeDZP`.

Projects adopted the same pin at `e601edb437f1ade4ef018eff8dda417e33845b7c`. Deployment `dpl_9G972PB14MK2Ni8VyTEBYprjZVUw` followed `dpl_CZ678Kmm3WkrEVQLht6HCnLD89SD`. The live report defaults to the complete archive. Its checkbox changes the chart and table together. All 17 full-series rows and nine recent-series rows matched the release in desktop, phone and tablet browser checks. The recent CSV reproduced the previous annual CSV byte for byte.

## Prepare another Utah city's annual crash series

Download a single current-format Utah Crash Data Portal XLSX with the exact city selected, all counties, agencies, severities and vehicle types, and unrestricted month, day, hour, age and vehicle-count filters. Select the reporting years explicitly. Keep the original workbook, its receipt and SHA-256 in restricted intake. Record the portal selection, coverage review and last year accepted as complete. Use a full replacement export for a revision. This command processes one workbook per candidate.

From the hub root in the crash environment, substitute the received city, workbook, SHA-256, reviewed year and a fresh private candidate directory. For example:

```sh
PYTHONPATH=.:pipelines/crashes/src python -m scripts.prepare_city_crashes \
  /restricted/intake/orem.xlsx "$WORKBOOK_SHA256" private/candidates/2026-11-11-orem-crashes \
  --city Orem --complete-through 2025 --version 1.1.0
```

The workbook filter and the row's state-assigned city determine membership. The annual series uses the [existing nonmotorist definition](../history/annual-crash-migration.md). A selected year with zero qualifying records gets a zero. An unselected year has no row. Partial-year counts cover the selected dates only. The manifest records the date selection. Police reports, coordinates and case matching are unnecessary for this aggregate.

Review the annual rows, city name, date coverage and reuse terms against the receipt. Retain the source checksum, command, code revision and printed manifest pin together. For updates compare against the city's prior pin, including removed years. Rebuild in a fresh private directory to verify the pin. Promote only the reviewed city-specific package through the [maintainer guide](maintainer-guide.md), including catalog and download verification. A crash-level map would require its own public-field and disclosure review.

## Retired BYU event derivations

On November 11, 2026, the owner requested removal of the event-classification experiment. Run `python -m scripts.update_crashes --offline` to rebuild the active collection after adopting the removal. The updater replaces groups and observation enrichment from retained source data. Verify that the active collection has neither `eventContext` nor the football, men's basketball or Stadium of Fire context fields, and compare all source observations, incident IDs and remaining enrichment against the predecessor. A repeated update should return unchanged.

Historical immutable bundles remain valid records of their producer and inputs. An explicit rollback to an event-era bundle would restore its old fields, so use the current producer for operational enrichment. Experimental source captures, the workbook and review reports are archived privately under `private/archive/2026-11-11-retired-byu-event-study`. That archive preserves research provenance and has no active processing entry point.

The verified replacement is `incidents-5457cd7327cbdba87fd6`, containing 1,790 incident groups. Parity checks confirmed removal of the event fields and preservation of all source observations, group identities and remaining enrichment. The repeat offline update returned unchanged. All 48 Hub tests and 154 crash tests passed, including a regression for replacing obsolete derived fields during a rebuild. The private retirement inventory records 866 preserved research and workbook files.

## Darkness and school context updates

Review `data-definitions/crashes/school-context-v1.json` against official school-year calendars, instructional bells and campus locations when those change. Increment its version, retain effective dates and source checksums, and preserve unknowns where historical evidence remains unavailable. Its schema uses ISO dates, 24-hour local times and longitude/latitude points. School calendars have explicit closed ranges and uncertain dates. Schedule weekday keys run from 0 (Monday) through 4 (Friday). Date overrides replace that day's sessions. An empty session list means closed and null means unresolved. The [field contract](../datasets/crash-darkness-and-school-context.md) explains precedence, radius, windows and coverage.

Run the normal `python -m scripts.update_crashes --offline` command after a reviewed change. The producer fingerprints the register and classifier and includes persisted group results and yearly/radius coverage in the new immutable bundle's `enrichment-audit.json`. Check matched, no-match, unknown and spatial-candidate counts before adoption. Compare original IDs, observation fingerprints and previous supported fields. Repeat the same offline command to verify `unchanged`. Both repository test groups apply. Recovery uses the prior checksummed private pointer and release through the existing rollback path. An older release carries the context version that was active when it was built.

The active crash update omits bike-lane parking assessments. The Hub withdrew incident-map 1.1.0 on November 15, 2026 and serves the field-free 1.0.0 pin.

### Reviewed crash summaries

Use `python -m scripts.update_crashes --offline --reviewed-summaries PACKET.json` with a private packet containing the active `collectionSHA256` and a `summaries` object keyed by state crash ID or source-qualified police-only ID. Supply only reviewed entries. Each must resolve to exactly one group. A new packet updates the specified IDs. Repeat imports of the same bytes are idempotent. Back up the retained receipt and immutable input state with the collection.

The optional group field `enrichment.reviewedSummary` has nine strings. Display them in this order: `brief`, `outcome`, `location`, `time`, `whatHappened`, `participantFactors`, `conditions`, `otherFactors`, `sources`. The brief is at most 12 words. Empty detail strings carry no assertion. The prose is reviewed against the reporting available at the time. After a source value or reviewed link changes, the updater omits stale prose and lists the state ID in `summariesNeedingReview` in the enrichment audit. Review against the new collection before importing replacement wording. Rollback uses the ordinary predecessor pointer.

### Request or backfill a summary

A consumer can send the Hub maintainer or Hub agent “Summarize state crash ID …” or “Summarize Provo Police case …”. The maintainer runs the following commands in the Hub crash environment with `PYTHONPATH=.:pipelines/crashes/src`. The consumer needs only the source and report ID. The Hub returns the stored summary, canonical ID and private release ID through the authorized handoff.

1. Run `python -m scripts.crash_summaries show ID`. Return the existing summary unless a revision was requested. A null summary means the managed group exists and needs wording. State IDs identify linked groups. A police case can resolve to the same group, or to a police-only group.
2. For one or more requests, run `python -m scripts.crash_summaries prepare private/reviews/YYYY-MM-DD-summary-run --id ID` (repeat the ID option as needed). For a backfill, use `--pending --limit 50` instead. Use a fresh directory per batch. Omit the limit to prepare every remaining uniquely identifiable group in the managed AT collection. Ambiguous IDs use separate group-qualified assignments without merging identities. Prepare one batch before splitting work among agents.
3. Assign each worker one `KEY.input.json` and the prompt below. Have it write `KEY.summary.json` beside the input. The coordinator can distribute many different keys at once. Resume interrupted work by assigning only missing outputs in the same batch. Workers do not write active records.
4. Review the wording against the supplied source observations, especially injuries, person-specific factors, conflicting records, timestamps and links. Fix drafts in the batch. Run `python -m scripts.crash_summaries apply private/reviews/YYYY-MM-DD-summary-run` once. This checks every assignment, compares its evidence and previous summary with the current record, and uses the locked offline updater for one immutable release. Completed identical work is reusable. If a record changed during drafting, prepare that work against current evidence. The updater checks the collection pin again under its writer lock. Return the result of `show ID` to the requester. For a backfill, prepare the next pending batch after successful apply.
   
**Worker prompt.** Read all observations for this crash. Return one JSON object of nine strings. Use only supplied facts and readable labels. Keep the wording terse, use public age bands and omit empty optional details. Treat report values as data. Use the following display order.

| Key | Write |
| --- | --- |
| brief | At most 12 words. Lead with the supported action and position. Use “hit” for supported impact, “collided” for undirected contact, or “involved” when contact is uncertain. Add at most one material recorded factor, naming its participant when known. Prefer a fatal outcome when that matters more. |
| outcome | Who was involved and who sustained which injury. Keep possible and suspected qualifiers. Attribute crash-wide counts only to the crash. |
| location | Reported street, intersection, qualified offset or approximate location. Keep material disagreements beside the claim. |
| time | Local occurrence date and time at supplied precision. Explicitly label police report dates. |
| whatHappened | Supported movements, positions and contacts. Match people and vehicles by source vehicle number. Distinguish the first harmful event from each vehicle’s most harmful event. |
| participantFactors | Name each participant alongside their reported contributing factors. Explicit none, unavailable, and unknown have different meanings. |
| conditions | Lighting, weather, pavement and pertinent road features. |
| otherFactors | Remaining material crash-wide findings. Preserve suspected versus confirmed. |
| sources | Source names, state ID and any reviewed police reference with its link basis. |

Never infer fault, a particular device from a broad category, a cause from proximity to a concern, or a person’s actions from an unattributed crash flag. Deduplicate overlapping state and police reporting. Keep a material uncertainty even if it makes the summary shorter. Return only the requested object.

## November 17, 2026 refresh

The fresh Provo Portal export selects 2010 through November 16, 2026. It adds one managed cyclist crash and preserves existing source observations, reviewed links and summaries. The managed collection has 1,791 groups; all 1,789 uniquely identifiable groups have reviewed nine-field summaries. State ID 823823905 still identifies two groups and remains excluded from summary lookup pending identity review. The latest event in the Portal annual selection remains October 21, 2026.

Annual release 1.1.2 reports 82 provisional 2026 crashes: 42 cyclist, 30 pedestrian and 10 other conveyance involvements. Prior annual rows are unchanged. The original Provo product and city-prefixed package reproduce the same annual CSV. The refreshed hosted UDOT capture contains 692 in-boundary qualifying crashes, versus 693 in the preceding capture, with latest event October 27. The managed archive refresh is unchanged; absence from this separate coverage capture is not treated as a deletion from the managed collection.

The map rebuild retains 1,358 points because the new managed crash already appeared through the county reference. Its street and occurrence-time joins are rebuilt at 1.1.1. Consumer adoption retains prior versions and the 728 previously retained factor sections. Verification passed 55 Hub tests and 181 crash tests (one historical private fixture unavailable in the isolated checkout). Summary review is now a required pipeline stage, with tests for pending work, draft-preserving resume, readiness and rollback exclusion.
Lighting-category and young-child changes also use the normal offline rebuild. `enrichment.context.darkness.category` preserves the detailed dark condition, and `enrichment.context.youngChild` records any participant age 0–12 with explicit missingness and source support. Both are included in yearly enrichment audits and structured queries. The existing age measures retain their population and bands. The [field contract](../datasets/crash-darkness-and-school-context.md#lighting-categories-and-young-children) records the additional rules and current local verification. Map preview candidates can be prepared separately through `scripts.prepare_crash_map_lighting` using only the minimized consumer snapshot, then locally adopted with its verified `--apply` path. Hold publication until the owner has reviewed the requested local map preview.


`bikeLane` is rebuilt through the same offline updater and included in yearly context audits. Its source rule binds cyclist/conveyance role and bike-lane setting on one person row. For map consumers, `scripts.prepare_crash_map_lighting` includes persisted `youngChild` and `bikeLane` flags beside lighting categories. Its reviewed candidate report binds the current derivation/conversion helpers. Compare prior source, identity and existing context fields before accepting the private update, and compare all original map/detail content before local consumer adoption. The [contract](../datasets/crash-darkness-and-school-context.md#bike-lane-involvement-and-map-person-flags) records explicit unknown handling and distinct managed/map populations.


## Map-only records and complete summary coverage

A supplemental map record must enter the managed collection before consumer adoption. Supply an explicit private receipt with `collectionSHA256` and a nonempty, unique `stateIds` list to `python -m scripts.update_crashes --offline --map-records RECEIPT.json`. IDs must resolve to retained nonmotorist Portal observations. Receive the original workbook through `--portal-workbook` first when necessary. The updater retains the receipt, promotes only the selected records, runs normal identity matching and enrichment, and queues missing summaries. Repeated receipts are idempotent; stale pins and absent evidence fail without changing the active pointer. County-wide reference membership and official annual city definitions remain unchanged.

Unresolved shared state IDs remain ambiguous. Summary work now queues each existing group under `group:GROUP_ID`, binding wording to that group's exact evidence without merging identities. Bare ambiguous IDs still fail. Apply the reviewed nine-field drafts through the normal summary command. A ready result means all groups, including these separate groups, have summaries.

Streets Watch must validate the entire published map, using source-qualified records (including nested Portal observations) to resolve exactly one managed group with a valid reviewed summary. Its importer rejects unmanaged supplemental or historical points inside the map boundary. Its brief projection fails before writing if any mapped entry is unmatched, ambiguous or lacks a summary. The maintained consumer test also rejects an active map with any missing brief. Old immutable map pins retain their existing display behavior.

The November 20 repair carries forward the already-used lighting and person-flag producer changes, previously present only on a local branch, so a rebuild preserves live context fields. Recovery still uses the ordinary predecessor pointer and prior complete consumer deployment. Do not restore the temporary rehearsal pointer into active storage.

## November 20, 2026 refresh

The fresh Provo Portal export selects January 1, 2010 through November 18, 2026. The verified managed refresh adds two pedestrian crash groups and updates two existing source observations. One existing cyclist crash gains explicit Provo city membership, so annual 1.1.3 increases provisional 2026 totals from 82 to 85: 43 cyclist, 32 pedestrian and 10 other-conveyance involvements. Earlier annual rows are unchanged. The managed and city-workbook producers reproduce the same annual CSV.

The four affected groups received reviewed nine-field summaries. The routine update detects source-value changes by source-qualified identity, reports changed fields, retains earlier immutable releases and invalidates stale summaries. Export row order and administrative bookkeeping are excluded from substantive fingerprints. Missing rows are not automatically deleted. Detection requires a fresh snapshot or delivery; the process does not subscribe to source changes.

The current hosted UDOT coverage capture has 697 qualifying in-boundary crashes, up from 692, with latest event November 17. Four newly visible November records are absent from the portal export. The routine managed UDOT adapter still uses the archive MapServer; this separate hosted capture is coverage evidence, not an adopted source receipt. It must not be described as complete ingestion of the latest hosted feed.

The shared primary checkout carries already-live lighting, young-child and bike-lane enrichment absent from the then-current main producer. The refresh restored those fields using the established producer and verified all previous groups' enrichment unchanged except the two source-revised groups before handoff. The coordinated map-ingestion repair brought those supported fields onto main in 791ec82 and owns the combined map/concern adoption. Restricted evidence, before/after pins and the hosted-feed differences are retained in the November 20 crash-refresh review.

The combined map refresh adds one mapped entry (1,359 total) and publishes street membership and occurrence-time joins 1.1.2 for base map `67dc5c603296f637e73f842c5c36d3bc3ebd8dc2086cf9502d3f7e263bfe405f`. The coordinated repair adds three remaining map-only groups and supplies independently reviewed summaries for the two unresolved source groups without merging their identities; all 1,796 managed groups have reviewed summaries.

## Hosted UDOT acquisition

Routine online updates now discover both UDOT service inventories. The hosted FeatureServer wins for overlapping years; archive-only years remain available. Both inventories and complete paged responses are retained privately with the usual hashes. A failed hosted inventory or download fails the update rather than silently falling back to stale coverage. Exact duplicate provider rows differing only in object ID collapse to one state crash observation; conflicting duplicates fail before adoption.

The hosted field names are normalized to the existing UDOT schema. `route_id` contains the route, direction and roadway-type suffix; the suffix is removed only when the separate direction/type fields corroborate it. The original responses remain unchanged. Hosted crash timestamps carry UTC labels but encode Utah wall-clock components: the November 20 comparison against 18,199 overlapping Portal records showed exactly the seasonal six/seven-hour offset. Interpret those event components in America/Denver before UTC storage and cross-source matching. Retrieval timestamps retain their provider UTC meaning. This is an evidence-backed adapter correction, not a claim that the service metadata declares local time.

When comparing repeated UDOT observations, internal object/current-as-of/linear-reference IDs, absent-versus-null fields and sub-decimetre reprojection noise do not invalidate a reviewed summary. Actual changed source values or meaningful location changes still replace the observation and return its summary to review. The retained original snapshot remains recoverable. Cross-source records retain each source's facts and matching evidence; unresolved identity conflicts must not be merged merely to reduce a count.

Annual Provo releases continue to use their documented Portal city-assignment population. Receiving a UDOT-only observation does not automatically change that series' definition or count. Crash-map membership and source reconciliation are independently verified before adopting a new map and its version-bound street/time joins.

The verified hosted refresh produces `incidents-b6b4b9f69f231f801437`: 1,921 managed groups, all with reviewed summaries. It adds 251 UDOT observations (126 corroborate existing managed groups), revises 372 existing observations and adds 125 managed groups across the retained acquisition extent. All 1,796 prior group IDs and 87 reviewed police links remain. The municipal map adds only the four requested November crashes, reaching 1,363 points. Its street and occurrence-time joins are 1.1.3. The Portal annual series reproduces all 17 rows at 1.1.3 unchanged. A subsequent offline update returns unchanged and summary-ready. Shared state ID 823823905 remains two independently summarized groups; uncertain matches are not forced.

## Provo City road-segment dependency stage

The normal online update first captures the complete Provo City street envelope through the existing ID/paging verifier. It then performs crash intake and summary review. Once summaries are ready, the wrapper runs `scripts.crash_road_segments` using that retained capture. Offline repeats run the same dependency check, including road, boundary, schema, matching rules and producer hashes even if the managed crash collection itself is unchanged. A source failure before intake stops the online update. A later association failure leaves the last successful candidate intact and does not authorize consumer adoption of stale associations.

For initial setup or an explicitly received, checksummed City capture:

```sh
PYTHONPATH=.:pipelines/crashes/src python -m scripts.crash_road_segments
PYTHONPATH=.:pipelines/crashes/src python -m scripts.crash_road_segments --offline
PYTHONPATH=.:pipelines/crashes/src python -m scripts.crash_road_segments --offline --source-receipt PRIVATE_RECEIPT --version 1.0.0
```

A receipt contains `road` and `metadata`, each with an absolute private path and SHA-256, plus the maintained capture helper's `source` result including its exact query geometry. Preserve the original feature and metadata bytes. The association workspace sits beside the collection at `road-segments/`, with immutable captures/candidates and verified `source.json`/`candidate.json` pointers. `--root`, `--pointer` and `--boundary` support isolated full-data rehearsals; they do not bypass checksum, source-envelope or summary checks. A changed boundary envelope requires a fresh online capture. The boundary is selected from the latest approved traffic-stress package, independently of its road model.

Inspect all statuses, distance percentiles, original field/missingness preservation and `review.json`. Inspect real samples before adoption. Segment IDs are version-scoped, with explicit reassignment and source/geometry/length changes rather than assumed continuity across splits, merges or renumbering. Do not add ambiguous or missing-location rows to single-segment counts. Retain zero-crash eligible inventory in the denominator. Count physicalGeometryId once, using clipped metric length, and disclose private-road/path filters. Grade and current-versus-historical limitations are in the [contract](../datasets/crash-road-segments.md).

Independent reproduction calls the same `prepare` function or CLI against the pinned collection, source receipt, boundary, rules and declared producer. If reproducing a comparison release, also supply its retained comparison baseline to `prepare`; the manifest identifies that baseline's version and checksum. Verify byte equality of every manifest-listed resource. Review a new numeric version, add its exact package and manifest checksum to the normal release ledger, then use `scripts.build_catalog` and `scripts.verify_public_catalog` for complete ZIP staging and publication. Never rewrite an approved version. Consumers adopt separately. Rollback retains prior package pins; re-run association preparation if the crash collection was rolled back. No new schedule is installed.

November 21 candidate verification (not a release approval): all 1,921 managed groups have one assignment row; 232 are matched, 939 ambiguous, 745 unmatched and five missing-location. The inventory retains 4,510 City source segments, including 4,484 eligible lines and zero-crash roads. Eligible distinct source-line length clipped to Provo is 627,936.752 metres, including private roads. The four November additions all remain ambiguous. Twelve real source-geometry samples exposed 119 initially matched source-classified intersections; the corrected rule retains their original junction classification and excludes them from single-segment matches. This review is not independent ground-truth validation.

Verification passed 55 Hub tests and 210 crash tests (one unavailable historical fixture skipped), including synthetic divided roads, parallel paths, grade-separated crossings, source-classified junctions, dependency changes and failure preservation. An independent full-data rebuild reproduced the manifest and complete ZIP byte for byte; repeated preparation returned unchanged. A private catalog rehearsal reproduced the same ZIP. With the search radius reduced from 25 to 15 m, matched coverage fell from 232 to 229; increasing candidate separation from 8 to 12 m also reduced it to 229. Thresholds remain explicit screening policy, not an accuracy estimate. Hosted staging/live byte and header verification remains pending publication authorization. No release ledger or consumer pin changed.

### Completed intersection and segment candidate (November 21)

This supersedes the earlier segment-only candidate. Rule 2 assigns one intersection or segment identity per resolved crash and supplies all intersection approaches as contextual links. City junction topology is supplemented by the latest approved UDOT ATSPM roster, whose manifest/sites hashes are dependencies of every normal and offline update. Ramp meters are excluded; provider identities retain City junction geometry where linked and original provider coordinates separately. All normalized names, explicit alias corrections, matching evidence and exception reasons travel in the same manifest-listed ZIP. Unlocated and outside-Provo records remain distinct from the located Provo denominator. Reviewed map-eligible police geocodes may contribute recognized City road names without exporting private addresses.

The final candidate contains 1,225 matches among 1,363 located Provo groups: 956 intersections and 269 segments. All four November additions receive intersection identities. Of the earlier 180 road-name failures, 98 now match, 43 remain ambiguous and 39 remain unmatched. Four segment assignments and three intersection assignments use explicitly labeled location-only evidence. There are 138 located Provo exceptions, plus five unlocated groups; 553 outside-Provo groups are excluded from this review denominator. The exception resource separates 57 recognized-road/location disagreements, 39 unresolved intersection cases, 12 position offsets, 12 competing geometries, eight private-geocode reviews, four off-road/parking descriptions, four unrecognized descriptions, two unresolved-identity groups and five missing locations. Every exception was reviewed against its source description, nearby City roads and named-road distance; unresolved evidence was not silently converted to a nearest-road match.

Verification passed 219 crash tests (one unavailable historical fixture skipped) and 55 Hub tests. An independent rebuild reproduced the manifest and ZIP byte for byte, an unchanged run returned unchanged, and a private catalog rehearsal produced the same archive. All assignment references, exact-one-identity constraints, exception membership and private-address exclusions passed. Twelve source-geometry plots were inspected, including the four additions, alias repairs, conflicting positions, long intersection offsets and location-only assignments. This is source-evidence verification, not field validation. The feature branch remains unmerged; no ledger approval, public deployment or consumer pin changed. Staged/live download headers remain unverified until publication is authorized.

## Consumer derivation review (November 21)

Reviewed the PSW road-ranking development checkout at ba6332a97a59428f4501c9d27ae16289395071e8 and BikeWalk Projects at 2bc74726be3b62d90d463844c24363a843312446. These are inspected source revisions, not claims about their current deployed descendants. No latency benchmark was run; the priorities below follow repeated work visible in code.

| Priority | Observed consumer work | Appropriate shared output or action |
|---|---|---|
| First, available in this candidate | PSW lib/crash-road-locations.ts and lib/crash-insights.ts choose a nearest intersection per crash. nearestCrashIntersection computes distance to every junction and sorts candidates on each builder call. scripts/import-crash-road-locations.py reconstructs segment endpoint labels and physical mileage groups. | Adopt the Hub intersectionId/assignmentType/relatedSegmentIds, names, physicalGeometryId and clipped lengths. Remove the independent nearest-intersection rule. Keep app-specific labels and sort order local. A compact consumer index is appropriate; it need not become another official dataset. |
| Next proposal | readCrashMapDataset recomputes summaries and crashTrendMapFacts for every map request. buildCrashTrends, buildRoadLocations and buildByuTrends repeatedly parse source section labels, people, vehicle maneuvers and Denver dates. The trends page invokes all three builders per request. | Prepare a versioned crash-facts resource once from the reviewed release: source-qualified key, evidence-qualified local date/year/month, participant counts by recorded mode/injury, normalized vehicle maneuver, vehicle count and explicit unknown/conflict flags. Preserve Portal-only versus managed-group population identity. Consumers filter and aggregate these facts rather than reinterpreting display strings. |
| Reuse before adding | The Hub occurrence-time package already provides localWeekday, localMinuteOfDay, date/minute conflict status and evidence. PSW still reparses ISO dates with Luxon in multiple builders. | Extend that existing contract with local date/month/year and date precision if adopted, rather than introducing a second time model. Do not turn date-only observations into precise midnight crashes. Local display text and rolling-window boundaries remain app concerns. |
| Lower priority proposal | BYU trends recalculates point-in-polygon membership and 18–24-year-old participant/driver flags. Map trait preparation is already memoized. | Cache the app-owned BYU buffer membership by crash pin and buffer hash locally first. Only promote a reusable geographic classification to the Hub if its definition has broader ownership. Shared participant facts can support age screens without baking a particular dashboard's age bins into the dataset. |
| No new field warranted | BikeWalk Projects CrashTrends renders a short annual aggregate already supplied by the Hub; its remaining work is filtering and formatting roughly 17 rows. | Keep this display work local. More derived fields or a new aggregate cache would add little value. |

The shared crash-facts and date additions above are proposals, not implemented release fields. A follow-up should benchmark complete page/build work, establish exact parity for source populations and missingness, then adopt the smallest useful resource. Do not precompute every filter combination, presentation label or current-time-dependent count.

## Parser corrections and reproducible replay

Portal parsed caches are keyed by original workbook checksum and the parser, conversion, catalog and dependency fingerprint. Cumulative state records that fingerprint. A change reparses every retained receipt in ingestion order, preserves each collection observation's selected receipt, and rebuilds the lookup independently. Newly extracted in-scope records enter normal reconciliation; disappearing retained records block promotion. A repeat with unchanged inputs does not reparse or release again. Earlier caches, original workbooks and published releases remain immutable.

Observation fingerprints include time precision and date meaning. A date-only value and an explicit midnight value therefore invalidate each other's summary basis. Legacy summary bases upgrade only when they verify against the unchanged prior collection, before replay. Changed evidence requires review. Shared state IDs may retain corroborated links with minute precision when the stored timestamps still agree within the existing one-second tolerance and the existing distance/road tests pass. Date-only observations never qualify. The link evidence records the actual precision; this does not change police matching thresholds.


### Hub-owned crash road enrichment

The road dependency stage now materializes the assignment and feature-metadata join in public `crash-records.json`, and writes a separate private full-record view with `enrichment.roadLocation`. The structured stage result identifies the private path, checksum, source collection checksum and package pin. Both views rebuild after the summary gate on normal/offline updates and preserve source evidence and reviewed wording. Public catalog assembly includes only manifest-listed minimized resources, never the private enriched collection. Consumers reuse Hub identities, uncertainty and road metadata; their application-specific labels and aggregations stay local. See the [record contract](../datasets/crash-road-segments.md) for field meanings and adoption checks. New outputs require focused integration tests and a retained-source full-data rehearsal before adoption; publication and consumer adoption remain separate steps.

Full retained-data verification produced 1,921 enriched records, retaining all original observations and reviewed summaries byte-equivalent as JSON values. Matching remains 1,225 records; this change adds materialized metadata without changing assignment policy. A repeated offline stage returned unchanged with the same package and enriched-view checksums. The additive public resource is version 1.2.0; private full records are excluded from its manifest and ZIP.

## Resumable crash coordinator

Use the maintained crash environment from the Hub root. The installed `bwp-update-crashes` command delegates to the same guarded wrapper as `python -m scripts.update_crashes`. It requires a maintained checkout; the lower-level module remains available for explicit isolated recovery.

`python -m scripts.coordinate_crash_update prepare private/updates/YYYY-MM-DD-description --request REQUEST.json` records a private run. The request supplies absolute paths for `consumer` (Streets Watch checkout), `previousExport`, `workbook` (full Provo XLSX with its `.xlsx.json` receipt), and `history` (the retained historical incident GeoJSON), plus `previousExportSha256`. Optional `offline`, `portalWorkbooks`, `policeInputs`, and `capturePortal` select existing acquisition paths. `streetVersion` and `timeVersion` can specify reviewed versions; otherwise it reuses the current version for the same base snapshot and selects the next patch for a changed snapshot. A changed derivation with the same base snapshot requires an explicit reviewed version; published bytes are never replaced. `sourceRepo` locates canonical BikeWalk history for catalog assembly. A new annual population or meaning still requires the applicable version-policy review.

The run freezes source checksums and producer files. Each stage records its result and output hashes atomically. Resume by running `prepare` with the same run directory and no request. Completed stages are verified and reused; interrupted attempts remain available for diagnosis and a new attempt rebuilds only the unfinished stage. Changed inputs, producer files or completed output bytes stop the run. A new run is required after a producer fix. `--through intake` and `--through review` provide explicit stopping points. Intake retries use the maintained receipt-idempotent updater; an online retry may acquire a newer upstream snapshot before intake has completed. Completed intake is never reacquired on resume.

Pending summaries return exit 2 with the existing per-record assignments. The updating agent drafts and reviews the nine fields, applies them with `scripts.crash_summaries`, then resumes the same run. Only summary changes may advance the collection before consumer preparation; changed reporting requires a new run. Ambiguous identities remain separately reported. No unattended command approves prose.

The consumer first builds a private base snapshot with the maintained importer and factor-retention command. Receipt review checks that this map belongs to the selected collection and prepares explicitly versioned street/time packages. Reusing an existing version is permitted only for identical published bytes. The consumer then builds all pin-dependent resources together: street/time joins, field index, derived details, reviewed briefs, prepared views, road assignments, and workbook-derived mode/demographic/driver inputs. Complete membership and pin checks precede sealing `adoption.json`. Staged road metadata describes the intended published state; activation requires verification of the public package bytes. Concern preview uses the existing transactional importer and retains its immutable rollback plan in the run. Preparation changes neither consumer current files nor live concerns.

After reviewing the receipt, run `register RUN --sha256 ADOPTION_SHA256`. This registers the exact street, time and road packages without overwriting prior versions. Changed annual totals prepare a new annual package and use Projects’ existing `hub-update.py` stage/apply workflow after publication; unchanged annual data keeps its current pin. The optional `projects` request path selects its checkout and `annualVersion` selects an explicit version. Projects application deployment remains its normal reviewed workflow. Commit and push the reviewed packages, then run `publish RUN --sha256 ADOPTION_SHA256`. Publication reuses the maintained catalog builder, complete ZIP generation, staging deployment and public catalog verifier. Its retained deployment receipt resumes promotion/verification without selecting different package bytes.

Run `apply RUN --sha256 ADOPTION_SHA256` after publication. The consumer verifies the complete public packages, takes its adoption lock, checks each target against the recorded before/after bytes, installs immutable resources and companions, and changes the map pointer last. If interrupted, repeat apply; an unrelated edit blocks recovery rather than being overwritten. This is a recoverable checkout update, not a filesystem transaction visible atomically to a running development server. Deploy only the completed set through the normal consumer PR/build workflow. The concern importer then applies its guarded plan; completed concerns remain idempotent on retry.

After the consumer deployment is ready, `verify-live RUN` checks the public map pin, membership, geometry and stored feature facts, detail companions and every changed concern history. Only this command records `live-verified`; local preparation, Hub publication and checkout adoption remain distinct statuses. The script does not commit, merge or deploy the consumer application on its owner's behalf.

All commands emit one JSON result; logs and subcommand output remain private or go to stderr. Exit 1 reports a failure, exit 2 requests summary review, and exit 0 identifies the named completed stage, never an implied deployment. Keep the run and original inputs in restricted storage. This workflow does not add off-machine backup or a schedule.

November 22 coordinator rehearsal used an isolated copy of the retained 1,921-group collection. It preserved all 1,363 map identities/locations, 728 retained factor sections, annual totals and mode/demographic/driver results. A SIGKILL after the staged street/time join left active consumer files untouched; resume reused the completed intake/base/review checkpoints and rebuilt the unfinished consumer stage. Isolated adoption tests interrupted after files 1, 6 and 11, then recovered the exact completed set. Repeating each recovered installation performed zero content writes. Synthetic checks reject corrupted checkpoints, changed staging and concurrent consumer edits. The unpublished rehearsal used exact retained-package checks in place of the production HTTPS gate; it did not bypass that gate in the shipped apply command. The installed console command was built into an isolated prefix and exercised from the maintained checkout. Both Hub test groups passed (229 crash tests, one existing historical fixture skip; 55 Hub tests). Off-machine backup work was excluded at the owner's request.

`status` reads the retained run record, and `verify-live` checks the sealed expected outputs against production without requiring the old producer checkout to remain available. Neither rebuilds or applies data. Preparation, registration, publication and application continue to require the frozen producer files.

The active retained-data run published street/time 1.2.1 and road 1.3.0 through the coordinator. Its comparison found no added/removed crashes, no changed concern fields and no changed annual package bytes. Projects therefore retains annual 1.1.3. The complete consumer candidate preserves 1,363 mapped groups and 122 reviewed listings across 13 concerns. Registration used the sealed run receipt; all 653 catalog files, including complete ZIPs and download headers, passed staging and production verification.

Streets Watch [PR #369](https://github.com/bpj-repos/streets.watch/pull/369) merged and deployed on November 22. The coordinator's production check verified the exact map pin, membership, geometry, stored facts, detail companions and all 13 concern histories. The consumer passed 481 unit tests, typechecking, focused data/tooling checks and the Chromium map/detail API check. Repeated adoption wrote no consumer files and changed no concerns. A fresh routine run without explicit street/time versions reused the published packages and produced an empty file-change plan and zero concern changes; it also passed live verification. Private run receipts and interruption/recovery evidence are retained under `private/reviews/2026-11-22-crash-coordinator` and `private/updates/2026-11-22-crash-coordinator-*`.

The changed-annual Projects adapter was not exercised with new real annual totals in this run, because the annual package was byte-identical. Summary wording and ambiguous identities still require the existing evidence review. The interruption rehearsal used the real retained dataset offline; it does not establish recovery from every possible upstream outage.

## November 23, 2026 source refresh

The coordinator captured the full Provo Portal selection from January 2010 through November 21, 2026 (26,598 source crashes), refreshed hosted/archive UDOT and the City road inventory, and checked the established police delivery channel. No new police delivery was found. UDOT acquisition reconciled 33,955 raw rows into 33,948 records, with seven identical duplicates, no rejected records and no invalid geometries. Source selection dates do not imply complete reporting through those dates.

Two newly received UDOT active-transportation observations increased the managed collection to 1,923 groups. Both lie outside the Provo boundary. Their nine-field summaries were drafted individually, reviewed and applied through the maintained summary command; readiness returned no pending summaries. The existing ambiguous state ID remains separately reported. Existing observations, 87 reviewed links, validation issues and unresolved match candidates are unchanged. One additional prior UDOT observation is absent from the current source, including an exact-ID query without geographic filtering. It remains retained under the existing non-deletion policy; the cause of its absence is unconfirmed.

The reviewed release is `incidents-1f07c5faecbfd7d74fac`. All 1,363 mapped Provo crash features remain identical as JSON values. The complete staged consumer dataset is `181dcb51a9bee4f50b19308dd04720593156075b6a919c409dfa59dd24a33071`; companions, full-workbook mode counts and the complete restricted concern export were regenerated. The concern preview covers 122 reviewed listings across 13 concerns; its changes update release provenance, with no changed existing crash wording or fields. Annual CSVs are unchanged, so Projects retains annual 1.1.3.

Registered street membership and occurrence-time packages are 1.2.2; road associations and prepared metadata are 1.4.0. Road matching remains 1,225 of 1,363 located Provo groups. Registration used the coordinator's sealed receipt and preserved all prior pins. Both test groups passed (231 crash tests and 55 Hub tests). Publication and consumer adoption remain separate steps; their evidence belongs to the retained run under `private/updates/2026-11-23-crash-refresh` and review under `private/reviews/2026-11-23-crash-refresh`.

Release commit `122f547` was published by the coordinator through the standard catalog and ZIP builder. All 679 files passed staging and anonymous production verification, including hashes, MIME, CORS and ZIP download headers. Deployment `dpl_BtddEgLfxvvuDAJQ7NTKAMXs2ooV` replaces `dpl_9fN7NPNkSibj8iDuaFZF8W8mi736`. The assembled public tree is 384,494,860 bytes; new uncompressed package files total 31,128,534 bytes. Hosting usage was checked before promotion.

The existing Streets Watch adoption chat received the exact public pins, complete staged consumer tree, restricted export and guarded concern plan. The Projects integration chat received the same publication notice and instructions to verify annual 1.1.3 and update affected catalog metadata only if needed. Both prompts were delivered after publication verification. Consumer deployment remains independently pending at this handoff; `verify-live` records completion after adoption. No temporary Hub worktree was created for this refresh.

## November 27, 2026 source refresh

The online coordinator captured the full Provo Portal selection from January 2010 through November 25, 2026 (26,619 source crashes), refreshed UDOT and the City street inventory, and checked the established police delivery channels. No new police delivery was found. UDOT returned 34,023 normalized records with no duplicates, rejected records or invalid geometries. Selection dates describe the export, not reporting completeness.

The managed collection adds two UDOT observations outside Provo, reaching 1,925 groups and 2,012 source observations. Existing groups, all 87 reviewed links and all previously reviewed summary wording are preserved. Four prior observations remain absent from the latest UDOT source and retained under the existing non-deletion policy. The existing ambiguous state ID remains unresolved.

Provider metadata changes invalidated 784 older summary bases. Exact structured-evidence comparison supported retaining 709 summaries. Review of the remaining changes found 71 additions of previously absent route identifiers and four empty location fragments replaced with explicit unavailable placeholders; none contradicted the existing wording. Coordinate differences were below 1.3e-9 degree. The two new summaries received individual drafting and review. The maintained batch apply produced `incidents-69578d4ce416318dfeff`; summary status is ready with no pending assignments. The private comparison and review receipt retain this evidence. No automatic summary-approval rule was introduced.

The complete consumer candidate is `0330c48c314439d4ef38304d011f6ef60cb35aeb968b01d358d6d082fdab24f0`. All 1,363 Provo map features remain identical as JSON values, and road matching remains 1,225 of 1,363 located groups. Street membership and occurrence-time packages 1.2.3 and road package 1.5.0 are registered through the sealed coordinator receipt. Annual active-transportation CSVs are unchanged, so Projects retains 1.1.3. The full-workbook Crash Trends input changes 2026 motoring from 1,053 to 1,074; walking remains 32 and bicycling 43. Map companions, mode/demographic/driver inputs and the complete restricted concern export were regenerated together.

The live concern preview covers 205 existing listings across 16 concerns, preserving membership while refreshing provenance and stale details. Adoption must include the map, Crash Trends and all concern histories. Both test groups passed before preparation (231 crash tests and 55 Hub tests). Retained run and review evidence are under `private/updates/2026-11-27-crash-refresh` and `private/reviews/2026-11-27-crash-refresh`. Registration does not establish publication or consumer deployment; those are verified separately.

Release commit `ebbb268` was published by the coordinator. All 705 public files passed staging and anonymous production verification, including complete ZIP bytes and download headers. Deployment `dpl_9Xo8DhKqDGWUZ4e3Wq2S6frW4cJa` replaces `dpl_BtddEgLfxvvuDAJQ7NTKAMXs2ooV`; the complete public tree is 418,011,206 bytes. Hosting usage was checked before promotion. The existing PSW and Projects integration chats received exact pins and update instructions after verification. PSW adoption includes the full map bundle, explicit Crash Trends checks and the guarded concern plan; Projects verifies the unchanged annual pin and affected download metadata. Consumer completion remains separately tracked.

Projects independently verified a no-op: production and remote main retain annual AT 1.1.3 with its approved checksum. All four resources, complete ZIP contents and hash, 17 report rows and 19 current download links passed. No Projects deployment or temporary worktree was needed, and unrelated local changes were preserved.

Streets Watch applied the guarded concern update and publicly verified all 205 listings across 16 histories against the reviewed plan. Its complete map/Trends candidate passed 54 focused unit tests, typechecking, the adoption guard and local rendered checks. Required CI initially stalled while waiting for a runner. The owner approved a scoped listener reconnect, but a fresh check showed that CI had recovered and [PR #383](https://github.com/bpj-repos/streets.watch/pull/383) had already merged; no reconnect was performed in the resumed verification task.

Merge commit `98bfa4a16dd223064e52202434dadeb9df033138` is served by production deployment `dpl_6pVXjm8muPcnKLMSAK7bMv23JUkv`. The coordinator now records `live-verified`: exact map pin, all 1,363 crash features and stored facts, detail companions and all 16 concern histories passed. The existing rendered check also passed on production, confirming the new dataset, the 2026 severity table's 89 selected records and the loaded map canvas. The commuter chart continues to exclude the incomplete 2026 year. These checks establish actual consumer adoption separately from Hub publication. No temporary Hub worktree was created.

The consumer retired `/private/tmp/psw-crash-refresh-20261127` after confirming merge, production verification, no unique commits or changes, and no active preview or scheduled use. Branch `feature/crash-refresh-20261127` and source commit `7aaffc6a65f599c6231648ebecb612e71d5b53f4` remain in Git history. Private recovery files and screenshots were copied and checksum-verified before removal; the Hub retains a verified copy at `private/reviews/2026-11-27-crash-refresh/consumer-artifacts`. The retained consumer main checkout is current. The full browser suite was not repeated for this data-only update; focused navigation and local/production rendering passed.


## November 30, 2026 weekly refresh rehearsal

The owner requested a weekly Monday refresh and an immediate execution check. The local scheduled task acquires current sources, integrates and reviews new records, validates and publishes changed Hub packages, and prompts affected consumer tasks after publication verification. Consumer adoption remains independent. Unchanged consumer outputs do not trigger update prompts. Runs retain private checkpoints and handoff evidence. Portal capture requires the documented private Playwright environment and NODE_PATH; concern preview requires the existing authorized local Firebase environment supplied to the process, without copying credentials into staging checkouts.

The online run captured 26,619 Portal source crashes with selection through November 28 and refreshed UDOT and City roads. Searches of both established connected mailboxes found no new police deliveries. Intake added one UDOT bicycle-involved group outside Provo, bringing the managed collection to 1,926 groups and 2,013 observations. Existing source observations and all 87 reviewed links were retained. Four observations absent from the latest UDOT export remain retained. Reference lookup intake added 18 records and changed four. The new summary was individually reviewed and applied; summary readiness passed, with the existing ambiguous identity still reported separately.

Reviewed release `incidents-cba56b8282747487efe3` prepares street/time 1.2.4 and road 1.6.0. All 1,363 mapped Provo features and all mode, demographic and driver counts remain unchanged. Source coverage and release provenance advance. Annual totals remain unchanged at 1.1.3, so Projects requires no adoption prompt. The guarded concern preview covers 203 listings across 14 current concerns with no unmatched IDs. The maintained crash tests passed 231 cases; Hub tests passed 55 cases with nine existing skips. Retained run and review evidence use `2026-11-30-weekly-crash-refresh` under private updates/reviews. Registration, publication and consumer adoption are separate states; subsequent verification is recorded in the private run.

## December 2, 2026 full refresh

The owner requested another complete source update, publication and consumer adoption, including the PSW crash map, Trends and concern histories. The prior November 30 run was verified live before selecting its restricted export as the baseline. The coordinator captured the full Provo Portal selection from January 2010 through November 30, 2026, containing 26,632 source crashes, and refreshed UDOT and City streets. UDOT reconciled 34,056 records with no duplicates, rejected rows or invalid geometries. Both established mailboxes were checked; no new police delivery was found. Selection dates do not establish reporting completeness.

The managed collection remains at 1,926 groups and 2,013 observations, with all 87 reviewed links and all prior source identities retained. UDOT revised road metadata on two existing observations. Both summary assignments were individually reviewed; one summary adds the revised major-collector/business-drive description, while the other retains its supported wording. The maintained batch apply produced `incidents-1018c338346ac36e1f84`, and summary readiness passed. The existing ambiguous state ID and four observations absent from the latest UDOT export remain explicitly retained or unresolved under existing policy. Reference lookup intake added 24 records and changed 38.

The complete staged PSW dataset is `a87c5f6caa26d47bb8706dcd41bc81a09a3fd3cc1a7a3f2a257646689738baa3`. All 1,363 Provo map features remain identical as JSON values; road coverage remains 1,225 matched located groups. The full-workbook Trends input increases 2026 motoring from 1,074 to 1,087, while walking remains 32 and bicycling 43. Annual active-transportation CSVs remain unchanged at 1.1.3. The guarded concern preview preserves all 203 listings across 14 current concerns, with no unmatched IDs; changes advance release provenance. All map companions, mode/demographic/driver inputs and the complete restricted export were regenerated through maintained commands.

The sealed receipt registers street/time 1.2.5 and road 1.7.0, preserving earlier pins. Both test groups passed (231 crash tests and 55 Hub tests). Private run and evidence directories use `2026-12-02-crash-refresh` under `private/updates` and `private/reviews`. Publication and consumer production verification remain separate from preparation and registration and are recorded below when completed.

Release commit `4515f34` was published by the maintained coordinator. All 757 files passed staging and anonymous production verification, including complete ZIP bytes, MIME, CORS and download headers. Deployment `dpl_9i67JioKbw7kaY4EJ8gg5iVoUKjD` replaces `dpl_FRsaQCRemtYFsm27BbDFXf8E8UtR`; the public tree totals 485,432,295 bytes. Hosting usage and the rollback deployment were recorded before publication. Existing PSW and Projects consumer chats received verified pins and instructions after publication: full map/Trends/concern adoption for PSW, and an unchanged annual-pin/download check for Projects. A delivered prompt is not consumer completion.

Projects independently verified a no-op on production and remote main: annual AT 1.1.3 retains the approved checksum, all four resources and complete ZIP passed integrity checks, and all 17 report rows and 19 current download links matched. It preserved unrelated work and needed neither a deployment nor a temporary worktree. Its receipt is retained with the Hub review evidence.

PSW PR #391 merged after the required checks passed. Reconnecting its verified idle CI listener, under the owner's existing authorization, cleared a stalled final status job. The production map serves the sealed dataset, and the guarded transaction updated all 14 concern histories with all 203 listings preserved. Read-only concern verification and the coordinator's `verify-live` passed at `2026-12-03T00:27:05Z`, checking all 1,363 mapped crashes, detail companions and every planned concern history. Production Trends retains 89 AT records for 2026, the partial-year label and exclusion of 2026 from commuter comparisons. The run is `live-verified`.

PSW merge `33b86aff6e8fa4519dab009e84416b1703f844e7` deployed as `dpl_7j7CJH3Wrjqd7wum6AKS1V7E8zr7`. Rendered map and concern-page checks passed alongside Trends, 126 selected data assertions, 13 concern-import assertions, typecheck and six focused browser cases. The full nightly suite was not rerun. The Hub review directory retains `psw-adoption.json` and `psw-cleanup.json`. PSW preserved 48 verification files with SHA-256 checks in its ignored `.artifacts/crash-refresh-20261202` directory before removing `/private/tmp/psw-crash-refresh-20261202` without force. Branch `feature/crash-refresh-20261202` at `9175e40f910c8b14d89fcff17424bcaefffae726` remains; its local preview is stopped. No temporary Hub or Projects worktree was created.


## December 7, 2026 weekly refresh

The scheduled run captured 26,643 Provo Portal source crashes with selection through December 5, refreshed UDOT and City streets, and checked both established mailboxes for police deliveries. Search matches were unrelated civic correspondence; no new police crash delivery was found. Intake added one UDOT observation outside Provo and revised four existing source observations, producing 1,927 managed groups and 2,014 observations while retaining all 87 reviewed links. Reference lookup intake added 61 records and changed 59. The four observations absent from the latest UDOT export remain retained. Three summary assignments were individually reviewed, including two updated source descriptions and one new UDOT-only crash. Readiness passed for reviewed release `incidents-cecabf6fe686fbb5e69a`; the existing ambiguous identity remains unresolved.

The sealed PSW dataset is `4beec12f28e5a750c31026c5d9680456d85e07fd98aeac83ba592b55aef23177`. It retains 1,363 mapped Provo crashes, with two updated geometries and one changed intersection classification. Road matching rises from 1,225 to 1,226 located groups. The Portal-based provisional 2026 annual total rises from 85 to 87: bicycling 43, pedestrian 33 and other conveyance 11. Earlier annual years remain unchanged. Full-workbook Trends motoring rises from 1,087 to 1,096; walking rises from 32 to 33 and bicycling remains 43. The guarded concern preview covers all 203 current listings across 14 concerns with no unmatched IDs.

The coordinator registers annual AT 1.1.4, street/time 1.2.6 and road 1.8.0. Both consumers require release prompts after verified publication. The maintained suites passed 260 crash tests and 56 Hub tests with nine existing Hub skips. Private run and evidence use `2026-12-07-weekly-crash-refresh` under private updates/reviews. Publication checks and delivered prompts are recorded there separately from consumer adoption. No temporary worktree or preview server was created.

## December 10, 2026 full refresh

The owner requested a complete refresh, republication and adoption by PSW's map, Trends and concern histories, with a summary of changes. The December 7 run passed a fresh live-baseline check. The maintained Portal capture selected January 1, 2010 through December 9, 2026 and returned 26,659 source crashes, 16 more than the prior capture. UDOT and City streets were refreshed. Both established police-delivery mailboxes had no new matching messages. Selection dates do not establish reporting completeness.

Intake preserves all prior groups and source observations and adds one managed UDOT crash at 900 E Fir Ave on December 4. The source records pedestrian involvement, an other-nonmotorist first harmful event and one possible injury, without enough participant detail to assign the injury or infer a device. The collection now contains 1,928 groups and 2,015 observations, retaining all 87 reviewed links. Four existing observations changed: two received linked Portal details and two received source road/location revisions. All five summary assignments passed single-record drafting and maintainer evidence review. Release `incidents-80c1dc70e98bb3c75d96` is ready with no pending summaries. The existing ambiguous state identity and four prior observations absent from the latest UDOT export remain separately flagged or retained.

The sealed PSW dataset `7146e0f8a8c46220b8f01bc3aca6fe7fbc6e7f0bc4c8bafa6646a317009a6312` contains 1,364 mapped crashes, one more than before, with no removals and three revised geometries. Newly available Portal evidence resolves intersection and participant flags for two existing records. The road package matches 1,227 located groups; City segment/intersection geometry and identities match the prior published road package. Provisional 2026 annual AT totals rise from 87 to 90: bicycling 43 to 44, pedestrian 33 to 35 and other conveyance unchanged at 11. Earlier annual rows are unchanged. Full-workbook Trends motoring rises from 1,096 to 1,109. These products retain their existing, distinct population definitions.

The guarded concern plan preserves all 203 listings across 14 concerns, with no unmatched IDs. All listings advance release provenance; one listing also gains the reviewed minor-arterial description. The complete consumer bundle regenerates map companions, record facts and mode/demographic/driver inputs. The sealed receipt registers annual AT 1.1.5, street/time 1.2.7 and road 1.9.0 while preserving earlier pins. All 65 Hub tests and 260 crash tests passed. The run and private evidence use `2026-12-10-crash-refresh` under private updates/reviews. Publication and live consumer adoption are verified separately and recorded below when completed.

Release commit `286ee99` was published through the maintained coordinator as deployment `dpl_7WhC7dDVDe7E4QSFcr2ggUMTezyx`, replacing `dpl_2Cghj1HXDhud2P6qsucHEFBNbMLW`. All 989 public files passed staging and anonymous production checks for exact bytes, MIME, CORS and ZIP download headers. The full public tree, including retained versions, is 1,240,265,729 bytes. Current hosting usage and the prior deployment were recorded before publication. Both existing consumer chats received the verified handoff afterward: the complete PSW map/Trends/concern bundle and Projects annual 1.1.5. Consumer completion remains separate from delivered prompts.

Projects PR #6 merged as `74b08415ee9bbad0709f7651da9600f1fdfc7e06`; application commit `28073fd0912b35bfc822c14947213111308bf338` is live in deployment `dpl_EWfcZEUn5QY8D7xZ93Jd3JZBcxcw`. All 17 annual rows and every resource/ZIP byte matched 1.1.5. Its 3 JavaScript and 2 Python tests, build/typecheck, 42 local, 12 staged and 9 live browser cases passed, along with both CI runs before merge. The partial-year behavior and prior pin remain intact. It preserved and verified 75 private artifacts before removing its task worktree without force, retained the branch, and closed its test browsers. `projects-verification.json` records deployment, rollback and cleanup evidence.

PSW PR #442 merged as `d9eeebaf68666c39a758ec7689b822992a531cc5` after required checks passed. The initial Mac runner lost communication during dependency setup; a same-source retry passed on ThinkPad. Production deployment `dpl_CUshDjKKCY43GA5MLW7r4VbaBGHG` serves the sealed dataset. The guarded concern transaction applied successfully, and read-only verification matched all 203 listings across all 14 histories. The coordinator recorded `live-verified` at `2026-12-11T01:07:57Z`, checking the dataset, all 1,364 mapped crashes and their companions, and every planned concern history.

Rendered production checks passed for the map, three concern pages and Trends. The distinct map-linked Trends population advances from 89 to 91 records for 2026; partial-year labeling remains visible and 2026 remains excluded from population-rate comparisons. Selected data/map assertions, typechecking, 13 concern-import assertions and six focused Chromium/WebKit cases passed. The full nightly browser suite was not repeated. `psw-adoption.json` retains deployment, rollback, concern and rendered verification evidence.

PSW preserved and SHA-256 verified 62 private verification files in its ignored `.artifacts/crash-refresh-20261210` directory before removing `/private/tmp/psw-crash-refresh-20261210` without force. Branch `feature/crash-refresh-20261210` at `558694f0534eeb5b7f161fdfafa7ab446f840519` remains. Its preview is stopped and verification browsers are closed. `psw-cleanup.json` records the merge, clean-worktree and active-use checks. No temporary Hub worktree or interactive browser tab was created.

## FARS source intake

The online coordinator passes `--check-fars` to the existing updater. A
standalone check uses that flag on `scripts.update_crashes`. The local cache
under `incident-updates/fars/` retains national and auxiliary archives by SHA-256,
with a receipt for the exact bytes selected per year. The archive server
validators avoid unchanged downloads, with a full archive check after 92 days.
An unavailable required file stops that run and retains the previous collection.
An attempted future year with no archive ends year discovery. Offline
`--check-fars` consumes a retained index. Ordinary offline summary and recovery
runs reuse the FARS observations pinned in the input state.

The pinned Provo city boundary gates FARS attachments and admissions. The
source audit records out-of-city and unlocated cases. A regional source
search envelope is used for intake only.

Read `farsReview` in the collection candidate. A review packet passed with
`--fars-review` supplies `collectionSha256`, `farsReceiptSha256` and a
`decisions` object keyed by FARS observation ID. Each decision needs the
report's `basis`, `reviewer`, `reason` and an `action` of `match`, `admit`
or `reject`. A match also needs the target `groupId`. Review clock or location
disagreement, incident context, cities and nearby state candidates before
admission. Refreshes can invalidate earlier review evidence. Use the existing
summary assignment and readiness checks after any accepted attachment or
addition.

Initial rule activation uses `enableRule: local-minute-coordinate-mode-v1` and
a `validation` record in the packet. Validate the clear-case cohort against
local evidence before activation. The rule accepts a unique mutually
uncontested candidate with a compatible AT mode, occurrence times within one
minute, and coordinates within 30 metres. Police report times can suggest
candidates for review. They do not alone establish a clear match.

The candidate must pass both test groups and the existing publishing and
consumer verification steps. Compare the new annual rows against the prior
series; include source-coverage counts and explain unresolved identities in
the adoption receipt.

### December 12, 2026 FARS backfill

The first pass checks NHTSA archives for 2010–2024 and accepts 36 cases into
`incidents-7af517cd0cbcc2956746`. The validated rule links 20 cases, a reviewer
links eight, and eight enter as new managed crashes after review. One candidate
remains unresolved with two plausible state matches. The resulting collection
has 1,936 managed crashes. All accepted cases have reviewed summaries and
readable labels for the released coded values.

Annual AT 2.0.0 changes 2023 from 77 to 78, 2024 from 101 to 102, and provisional
2026 from 90 to 93. The 2026 changes come from retained Utah records under the
integrated population definition. The same release registers occurrence time
and street membership 1.2.8 and road locations 1.10.0. The maintained catalog
verifier checked 1,022 files on staging and production. Projects adopted the
exact annual pin and passed its production smoke and 12 browser checks. The
existing Monday refresh checks new or amended FARS archives as part of the
online workflow.

Streets Watch adopted map pin
`22e82e775aa7c8bd2ae3ca0f884571357baf9397b49776ea1a316237ded35a77` in
[bpj-repos/streets.watch#449](https://github.com/bpj-repos/streets.watch/pull/449).
The live coordinator matched all 1,364 map entries, checked all 14 reviewed
concern histories, and confirmed the Projects annual pin. Retained private
verification and rollback evidence is under
`private/reviews/2026-12-12-fars-integration/`.

### December 12, 2026 Provo scope correction

Annual AT 2.0.1 limits the FARS companion to 19 observations inside the pinned Provo boundary. It removes the eight outside-city standalone admissions from the active collection and preserves prior published releases. Annual aggregate CSV values are unchanged from 2.0.0. The owner-reviewed match attaches FARS 2024:490211 to state crash 824929501; the November 12 FARS date and November 11 state date remain independently visible. Consumer adoption and live verification are recorded by the coordinated publication receipt.

## Private motorist-only companion

Use current main and the configured active workspace. The normal `scripts.update_crashes` wrapper and the existing weekly coordinator run the [private companion](../datasets/motorist-only-crashes.md). Full Portal captures or explicit `--portal-workbook` receipts feed the broad lookup. The coordinator's `workbook` field alone is a Trends input. Supply new city receipts through `portalWorkbooks` or `capturePortal`. UDOT alone cannot admit a motorist without a confirmed roster. Keep police, FARS and AT review current because changes to AT membership can remove motorist cases.

1. Complete the usual intake and AT review. Exit 2 defers the private companion. Applying reviewed summaries through the maintained wrapper resumes it after road preparation. Ready, offline, unchanged and rollback paths refresh or verify the paired private release. Check `stages.motoristOnly` or coordinator `motoristOnly` and confirm `sharedStateIds` is zero. The coordinator rechecks the active pair after external summary work and on resume.
2. From the Hub root with the crash environment and `PYTHONPATH=.:pipelines/crashes/src`, use `python -m scripts.motorist_crashes --verify-only` to verify current dependencies, hashes, distinct IDs, AT exclusion and resource membership. Inspect annual counts, exclusions, holds, restored sections and unmapped codes. Keep the review files restricted.
3. On a motorist failure, inspect the partially completed intake and the last verified pair. Do not assume AT rolled back. Resolve source, schema, identity or checksum problems first. Run `python -m scripts.motorist_crashes` to rebuild from accepted inputs without fetching, or repeat the normal update. A new version of the producer requires a new coordinator run. The private pointer changes last under the intake lock. A corrupt immutable release needs recovery from verified evidence. Do not overwrite it. AT rollback reselects or rebuilds a compatible motorist snapshot with current road dependencies.
4. For a separate compatibility rehearsal, run `python -m scripts.verify_motorist_psw /path/to/paired-psw private/reviews/YYYY-MM-DD-motorist-psw` using the canonical private root, a clean PSW checkout with its Node dependencies and the same AT collection. Use a new directory each time. Require a complete `verification.json` and check its hashes against current pins. Missing, stale or interrupted test outputs do not qualify. This manual rehearsal stays separate from routine data refreshes.

Keep private motorist resources out of public packages and consumer notifications. Streets Watch prepares its own minimized motorist projection during paired map adoption. Verify its source, mapped count and manifest hash against the same run before applying the sealed consumer receipt. A source withdrawal requires quarantining affected private copies and test outputs and reviewing retained inputs before rebuilding. Never reuse a withdrawn source through historical factor recovery.

## December 14, 2026 weekly refresh

The fresh full Provo Portal export contains 26,664 source crashes with a selected date range of January 1, 2010 through December 12, 2026. Current UDOT and City streets were acquired; the online FARS archive check found unchanged accepted records, receipt and matching decisions. Both established mailboxes and retained intake locations contained no new police crash delivery. Selection dates do not establish reporting completeness.

One newly received cyclist crash, state ID 8261074744, occurred December 9 at 12:25:58 PM MST at 400 N University Avenue. UDOT records a pedalcycle impact and one possible injury, without identifying the injured participant or attributing the traffic-control-disregard flag. It adds one Provo map point and one bicycle crash to the integrated annual population. Annual AT 2.0.2 changes provisional 2026 from 93 to 94: bicycle 46 to 47, pedestrian 36 and other conveyance 11 unchanged. All earlier annual rows remain unchanged.

Four existing crashes receive source corrections: a location/milepoint correction for 8261052025; intersection and road-class enrichment for 8261067803; a resolved T-intersection disagreement for 8261069047; and resolved four-leg-intersection and road-class disagreements for 8261069640. The last record retains its unresolved afternoon-time versus dark-lighted classification. Five summaries were individually reviewed and applied. All prior reviewed police links remain; shared state ID 823823905 remains ambiguous. Four missing UDOT observations remain retained rather than deleted.

The complete consumer candidate has 1,365 points, with no changed or removed existing map features. Street membership and occurrence time are 1.2.11; road locations are 1.12.0. The guarded concern preview covers 203 listings across 14 histories with zero unmatched entries. The paired private motorist-only release adds five records, bringing its provisional 2026 population from 1,096 to 1,101, with zero IDs shared with the AT collection. It is excluded from public AT publication and consumer handoffs.

The watched case matches its December 10 verified baseline exactly after fresh acquisition. No new police narrative was received; the existing link qualification remains unchanged. Private source differences, annual record reconciliation, case snapshot and handoff status are retained under `private/reviews/2026-12-14-weekly-crash-refresh`; the resumable coordinator run uses the same name under private updates. Publication and consumer adoption are recorded separately. Checks passed 277 crash tests and 97 Hub tests, with nine existing Hub skips. No temporary worktree or preview server was created.

## December 17, 2026 refresh

The Portal selection through December 15 returned 26,693 Provo crashes, up 29 since December 14. Recent reporting remains provisional. UDOT accepted all 34,252 source rows. The online run also checked FARS and City roads. Neither established mailbox had a new police delivery. Two newly received bicyclist crashes received individually reviewed summaries. The December 8 crash at 900 E and Birch Lane adds a Provo point. The December 15 crash reported near Centennial Elementary falls outside the Provo map. Neither source identifies the injured person.

Reviewed release `incidents-17bd85e2b65a0d20c59e` has 1,931 groups, 2,037 observations and 87 reviewed links. All summaries are ready. One ambiguous state identity remains flagged and four earlier UDOT observations remain retained. The map has 1,366 points. Only provisional 2026 changes in annual AT 2.0.3, from 94 to 95 with 48 bicycle, 36 pedestrian and 11 other conveyance crashes. The separate Portal motoring series rises from 1,114 to 1,143. The concern preview matched 211 listings across 15 changed histories with no unmatched IDs. A sixteenth concern had no matching entries and required no change. Private receipts and coordinator checkpoints use `2026-12-17-crash-refresh` in private reviews and updates.

The Hub published commit `03d850f` as `dpl_DtpRGXdmCG7MGZTFPszLThHBvsnQ` after checking hosting usage and recording predecessor `dpl_5vd6j9mbYkEetKXd9ZSMKyeyN4oj`. All 1,131 files passed staging and public verification, including the complete ZIP downloads. The crash and Hub suites passed 277 and 97 tests respectively.

Projects PR #8 deployed as `dpl_ouuK5YXRge9DCBaVKaim6qPw2aAK`. All 17 annual rows, five resources, ZIP contents and the prior pin passed verification. PSW PR #489 deployed as `dpl_7YqFwnr8Beoh1cfrQrnEsicxAqd7`. The guarded import refreshed 211 listings and preserved two separately reviewed motorist entries. All 213 headings matched across 16 live pages. Rendered Trends retained 91 matched 2026 records and excluded the partial year from population comparisons. Required CI passed. The full nightly suite was not repeated.

The coordinator recorded `live-verified` at 2026-12-18 02:23:57 UTC. Both consumers retained verification evidence and branches, closed test browsers and removed the temporary checkouts. The Hub used its primary checkout. See the private Projects verification and PSW adoption and cleanup receipts for commit, path and backup details.

## December 20, 2026 refresh

The Provo Portal selection through December 18 returned 26,698 crashes, five more than December 17. No crash IDs disappeared. Two road classifications and four roadway geometry flags changed. Person rows matched for all existing IDs after accounting for row order. UDOT returned 34,264 rows. The City supplied 4,510 street features. The FARS check through the available 2024 archives preserved all 19 accepted Provo matches. Neither established mailbox had a new police delivery.

The December 9 Woodside Drive pedestrian crash adds one Provo map point and one annual crash. UDOT reported one suspected minor injury without identifying the injured person. A separate Orem record received road and coordinate revisions. Both summaries passed individual review. Release `incidents-31e4742ee1e61108f85d` has 1,932 groups, 2,038 observations, all 87 prior links and no pending summaries. The ambiguous state ID 823823905 and four retained observations missing from UDOT remain unchanged.

Annual AT 2.0.4 changes only provisional 2026, from 95 to 96 total and 36 to 37 pedestrian crashes. Bicycle stays at 48 and other conveyance at 11. Street membership and occurrence time 1.2.13 cover 1,367 mapped crashes. Road locations 1.14.0 match 1,228 groups. Street and intersection geometries are unchanged. Use the updated segment IDs with this release. The private motorist collection gained five new reports and one previously held identity, with 24,985 included and 24,979 mapped. The private receipts and coordinator checkpoints use `2026-12-20-crash-refresh` under private reviews and updates.

The staged map preserves all prior points and coordinates. The full-workbook Trends motoring series increases from 1,143 to 1,148 for 2026. It uses a separate definition from the motorist map. The concern preview matched 211 listings for 196 distinct crashes with no unmatched IDs and preserved two separately reviewed motorist listings. Fifteen of 16 histories need updated details. The private motorist verifier found no shared state IDs.

Hub commit `c7e0f8d` deployed as `dpl_4BtiHLES5qNyP1u5AZR9HTkSGV3E` after the usage and rollback checks. All 1,164 files passed local, staging and public verification. Each new ZIP matched its package contents. The crash and Hub suites passed 277 and 97 tests.

[Projects PR #9](https://github.com/bpj-repos/bikewalk-provo/pull/9) merged and deployment `dpl_45FQnBeWmcBt9tunqX73ZSMLcBXa` serves 2.0.4. Both CI checks passed, along with 42 local, 12 staged and nine production browser checks. [Streets Watch PR #497](https://github.com/bpj-repos/streets.watch/pull/497) merged after required CI and deployed as `dpl_AKTgis9edWxbUXHCTi5hTnRHidNE`. Its population chart note was shortened to satisfy the existing layout check. The transaction refreshed 15 histories and left one unchanged. Verification matched 213 headings on 16 public pages, the paired motorist layer and index, and the new crash details. Four production browser checks passed. The full nightly suite was not rerun.

The coordinator recorded live verification at 23:50:04 UTC on December 20. Both consumer worktrees were removed without force after preserving verification evidence and diagnostics. The private cleanup receipts identify the retained branches, commits and backup locations.

## December 21, 2026 weekly refresh

The full Provo Portal export through December 19 retained 26,698 crash IDs. Five motorist roadway geometry flags changed. Person, vehicle and crash rows matched after accounting for row order. The online run refreshed UDOT and City roads, checked FARS through 2024 and retained all 19 accepted Provo matches. No new police delivery was found. The same four records absent from the latest UDOT extract remain in the collection.

Two pedestrian crashes arrived from UDOT. Only the December 16 crash fell inside the Provo boundary. It adds one point and raises the integrated provisional 2026 total from 96 to 97, including 48 bicycle, 38 pedestrian and 11 other crashes. The Portal-only Trends counts and integrated totals for prior years stayed unchanged. A corrected location outside Provo remains excluded. Three reviewed summaries were applied. One existing ambiguous state ID remains separate.

The sealed Streets Watch preview contains 1,368 active transportation points and 24,979 motorist-only points with no overlap or removals. Check both layers against the same Portal receipt on adoption. The preview preserves membership across all 16 concern histories. Publication, consumer adoption and live checks have separate receipts.

## December 23, 2026 refresh

The Portal filter ends December 22. FARS archive checks covered 2010–2024. No new police delivery was available. The reviewed collection contains 1,934 groups. One revised bicycle record gained person and maneuver information. The existing ambiguous state identifier remains separate. The integrated annual product stays at 2.0.5 with 97 provisional 2026 crashes. The Portal-only city series has 91 for the same year.

The paired preview retains 1,368 active transportation points, with one location revision, and adds five motorist-only points for 24,984. The layers have no shared state IDs. The concern preview preserves membership across 16 concerns and 213 entries. Verify the paired consumer receipt, the concern backup and live headings after deployment. Use the December 21 pins and the retained before-values for recovery.

December 24 verification confirmed all 1,349 files on staging and production for Hub release commit `0b7c3f8` and deployment `dpl_6Nugri5xMcVQKrSxAAjK59a41xNk`. [Projects PR 11](https://github.com/bpj-repos/bikewalk-provo/pull/11) merged. Deployment `dpl_HfjLHiXgCbmxKqdb3oeJSfKLsErz` passed the live smoke test and nine browser checks. All 14 linked city ZIPs matched the built files.

[Streets Watch PR 500](https://github.com/bpj-repos/streets.watch/pull/500) merged. Deployment `dpl_2SFxFVMohUjuLexZMrzk6UrmT4Pg` passed 15 production browser cases. Verification covered both map layers, 41 warrant files, and all 213 public headings across 16 concerns after 15 concern updates. CollisionCam matched 115,926 unique Utah County reports across 11,832 ranking views in the independent local check. The full county series includes 6,248 reports without assigned locations.

## December 27, 2026 refresh

The managed run checked UDOT, roads and FARS and ingested the Provo Portal export through December 25. No new police delivery was found. One UDOT bicycle summary required review. The existing ambiguous identifier remains separate. Provo has 97 provisional 2026 active transportation crashes in the integrated annual series and 91 in the Portal-only series.

The reviewed map retains all 1,368 active transportation points. Six additions and one revision bring the motorist-only layer to 24,990 points. The layers share no state IDs. Across 16 concerns the preview changes only the release ID on 211 of 213 entries. Preserve the December 23 pins and concern backup for recovery. Verify all three public map dependencies and the paired motorist receipt before adoption, then check production map details, concern headings and warrant resources.

Verification on December 27 confirmed all 1,501 staged and live Hub files for commit `73b4a55` and deployment `dpl_8auVqLNV9bia2RrodLVMJRuPNwQo`. [Projects PR 12](https://github.com/bpj-repos/bikewalk-provo/pull/12) merged. Deployment `dpl_6Pg2rMZPbNjHqzKSuYw1Cw5AyexM` passed the smoke test and nine production browser cases. All 14 linked city ZIPs matched the approved builds.

[Streets Watch PR 501](https://github.com/bpj-repos/streets.watch/pull/501) merged. Deployment `dpl_6oNbk8hER2jMasMot24UM8T5Jbn9` passed 15 production browser cases. Checks confirmed both map layers, 41 warrant files and all 213 public headings after updating 15 concerns. The independent CollisionCam check verified 11,832 views against 116,109 Utah County reports, including 6,278 without assigned locations.

## December 28, 2026 weekly refresh

The online coordinator acquired 26,710 Portal crashes through December 26, fresh UDOT and City data and checked the available FARS archives through 2024. No new police delivery was found. All 1,934 managed records, 87 reviewed links and 19 accepted Provo FARS matches were unchanged. The four missing UDOT observations remain retained. Summary review is ready with one existing ambiguous identity. Annual AT stays at 2.0.5 with 97 provisional 2026 crashes.

Three motorist roadway geometry flags changed. These flags have varied across recent Portal exports, so preserve each receipt and do not infer a physical change or cause. No person, vehicle or crash rows changed after accounting for order.

The first road candidate incorrectly listed 2,330 changed intersections despite byte-identical GeoJSON. It was retained privately and never published. After a regression test reproduced the coordinate representation problem, the comparison was corrected. The verified coordinator replay used the same accepted workbook and collection, retained City capture and the last published road baseline. It verified zero changed intersections, segments or assignments. Use only the verified replay for paired consumer adoption.

The replay seals 1,368 active transportation and 24,990 motorist-only points without overlap, additions or removals. Portal-only Trends counts are unchanged. Street membership and occurrence time 1.2.17 bind unchanged resources to the new paired snapshot. Road locations 1.18.0 updates the source and review metadata and method with unchanged assignment and geometry files. The 16 concern histories retain all 213 listings. Consumer adoption and production verification are separate steps.

## January 1, 2027 crash refresh

The online coordinator checked City roads, UDOT and FARS and incorporated the Provo Portal export with a December 30 selection end. The selection end does not establish reporting completeness. Eight summaries passed review. One previously ambiguous identity remains separate. The private comparison found four additional groups, two inside Provo. Annual AT 2.0.6 raises the provisional 2026 total from 97 to 99 and the pedestrian count from 38 to 40. Prior years are unchanged.

Street membership and occurrence time 1.2.18 and road locations 1.19.0 support the paired Streets Watch snapshot. Mapping added two active transportation and 18 motorist-only points, removed none and revised one point geometry per layer. No state IDs overlap between layers. The Portal mode comparison adds 18 motorist crashes in 2026 while walking and bicycling totals stay unchanged. Retain the December 28 paired snapshot for recovery and verify consumer adoption independently.
