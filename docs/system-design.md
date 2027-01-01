# BikeWalk Provo Data Hub system design

## Active transportation activity candidate (December 10, 2026)

`provo-active-transportation-activity` is a distinct private candidate with maintained
UDOT counter, MAG annual inventory and pilot ATSPM acquisition. `scripts.activity update`
orchestrates complete ID/page validation, immutable raw receipts, ordered revision replay,
source-qualified normalization, coverage, experimental index/sensitivity and deterministic
manifest/ZIP preparation. Per-source and historical-window refreshes use the same path;
offline replay performs no network acquisition. Nonblocking locks, verified checkpoints,
immutable outputs and a last-good status pointer preserve prior candidates on failure.
The only added runtime dependency is reuse of the Hub's existing Shapely environment.

Native passages, presses, requested cycles, buffered detections and modeled crossings remain
separate. Annual summaries never become daily data. Identical provider duplicates collapse;
changed observations retain revision evidence. Pinned municipal geometry distinguishes
Provo from regional reference sites. Configuration/recall history, source-through dates,
missing observations, provisional periods and source reuse limits stay explicit.

The owner accepted flawed measurements with a ± sensitivity range and exclusion of strong
apparent malfunctions. The fixed two-location index uses River Trail/1300 W and University
northbound, 2024=100, equal physical-site weights and matched month/day-type/bucket coverage.
The southbound malfunction period is excluded, and that device is outside the headline panel
for all years. The range covers panel/coverage choices, not statistical confidence or
citywide validity. Partial or unsupported periods remain withheld; signals are separate
measurements without an approved comparable baseline. [Method and scope](../data-definitions/provo-active-transportation-activity/contract.md).

Every export is manifest-listed; existing catalog assembly generates the complete download.
Exact owner manifest and source-reuse decisions gate registration. Public pins, consumers,
withdrawal semantics and deployment ownership are unchanged. The local catalog verifier now
accepts an explicitly constrained HTTP loopback origin for private rehearsals, retaining all
byte/MIME/CORS/attachment checks. There is no new hosted service, consumer change or installed
schedule. Monthly review is proposed only. Private receipts/backups must be restored separately
from Git using configured roots and explicit ordered receipts. [Operations and evidence limits](operations/activity.md).

Reviewed November 11, 2026 against the Hub implementation, release ledger, public catalog and consumer repositories. The catalog listed eight datasets. The [migration closeout](history/hub-migration-completion.md) records the November 8 baseline and its verification. Update this document alongside changes to the system under [AGENTS.md](../AGENTS.md).

The November 8 filesystem migration groups human documentation in docs, commands in scripts, reusable processing code in pipelines, definitions in data-definitions, approved packages in releases and regressions in tests. The [repository guide](../README.md) and [command index](../scripts/README.md) are the navigation entry points. The public URL layout, definitions and approved package bytes reproduce the pre-migration baseline. Local active crash data now lives under private/active/crashes, with restricted historical aliases and separate intake, candidates, reviews, exports, backups and archives. See [the migration runbook](operations/layout-migration.md).

## Dataset documentation

The root README links usage documents for the four main published datasets: transportation counts, Safe Routes to School, active transportation crashes and bicycle traffic stress. The README and usage guides link released repository packages; counts links its stored baseline pin and published download because its data files are reconstructed at build time. Existing dataset contracts remain authoritative. Documents without substantive usage notes carry an instructional HTML comment that can be removed when guidance is added. City preparation notes, the generated coverage/download table and related crash joins are linked within [the annual crash guide](datasets/annual-at-crash-aggregates.md). City registration and history reporting update that guide rather than the root README, with repository ZIP paths relative to the guide. The history command's structured output uses `outputs.guide` for that document. This organization changes no dataset bytes, manifest pins, release selection or consumer adoption. Verification on November 12 passed 52 Hub tests and 168 crash tests (one retained-private-map fixture skipped), checked relative documentation and release links, and confirmed the published counts manifest and ZIP returned HTTP 200.

## System and trust boundaries

The GitHub repository `bpj-repos/bikewalk-provo-data-hub` owns shared source interpretation and publishes approved, versioned files over HTTPS. Its Vercel project is `bikewalk-provo-data-hub` in `brycepjs-projects`. The mutable catalog lists available versions and manifest hashes. Consumers explicitly select a version, verify its bytes and keep local snapshots. All source intake and hub writes run through private maintainer tools. Projects and Streets Watch control their own adoption and application state. [Public catalog](https://bikewalk-provo-data-hub.vercel.app/catalog.json) · [Ownership contract](ownership.md)

```mermaid
flowchart TD
    S[Source stewards and received deliveries] --> R[Private originals, receipts and checksums]
    R --> T[Hub normalization, matching and shared derivation]
    T --> C[Private candidates and review differences]
    C --> A[Release-owner approval of exact package and reuse terms]
    A --> L[Approved packages and pin ledgers in reviewed Git]
    L --> B[scripts/build_catalog.py verifies and assembles full public tree]
    B --> H[Verified static Vercel deployment and catalog]
    H --> P[Projects verifies, reviews and adopts local snapshots]
    H --> W[Streets Watch adopts Safe Routes snapshot]
    T --> E[Reviewed minimized concern export]
    E --> I[Streets Watch preview, backup, apply and rollback]
```

Original crash workbooks, forwarded messages, detailed observations, matching evidence, review exports and recovery archives stay in access-controlled private storage. Local `private/`, `build/`, configuration overrides, environments and Vercel link state are ignored by Git. An ignore rule prevents accidental tracking through ordinary Git operations, while deployment safety comes from uploading only a separately assembled `public/` tree and `vercel.json`. Dataset-specific public-field validators and owner review govern disclosure. Concern exports travel through a restricted handoff to the importer and its backups. [Ignore rules](../.gitignore) · [Private crash operations](operations/crash-updates-and-recovery.md)

The source steward owns corrections at origin. The hub owns normalization, missingness, identities, shared measures, official subsets, public membership and withdrawal. Apps own annotations, concern membership, editorial additions and view filters. An app extension keys to source identity and release. Source-qualified station IDs are scoped to a year/layer. Crash source groups and reviewed links retain uncertainty and disagreement. An app reports a suspected shared-rule error for a corrected hub version. [Ownership contract](ownership.md)

## Products and acquisition

The [Provo traffic-warrant reference](research/provo-traffic-warrants.md) is dated documentary research, separate from Hub datasets and decision rules. It preserves city-reported findings, official source editions, contrary or incomplete evidence, and recommendation history. Its [inventory](research/provo-traffic-study-inventory.md) and metadata retain source links and checksums; downloaded originals, extraction and OCR evidence remain in the ignored private research run. This adds no transformation, scheduled acquisition, release, catalog resource or consumer interface. Presentation conclusions do not change published data or imply independently verified engineering findings or installed infrastructure. Future source additions extend the dated history rather than overwrite earlier determinations.

The companion [data-feasibility assessment](research/traffic-warrant-data-feasibility.md) proposes per-criterion confidence, urgency profiles and intervention pathways. It audits existing input capabilities, including the distinction between full motorist/AT source records and currently AT-only road assignments. A proposed report-evidence input would preserve PSW ownership, privacy and event provenance; no report export, new mapping, scoring pipeline or citywide warrant classification is implemented. Any future shared assessment requires reviewed definitions, input contracts and versioned release/consumer adoption under the ownership contract.

Movement-specific research can transcribe a city's crash-diagram arrows with page, orientation, date and interpretation limits, as demonstrated at 1460 N/1500 W. Such attributed diagram evidence remains separate from verified record-level travel-direction fields and source-identity reconciliation. The proposed correctability workflow does not infer headings from crash coordinates or publish a new direction dataset.

The [crash evidence/intervention crosswalk](research/crash-evidence-intervention-crosswalk.md) links delivered field names and canonical concepts to official treatment provisions and missing prerequisites. Proposed assessment fields are explicitly separate from source columns; no automatic correctability, phase inference or intervention classifier is implemented. Source-field definitions remain in the maintained crash catalog, while any future shared derivation requires its own reviewed contract and release.

| Product and version or export schema | Input and maintained producer | Published scope and consumer |
|---|---|---|
| `annual-transportation-counts` 1.0.1 | `scripts/build_counts_releases.py` reads checksummed CSV/JSON Git blobs at the source commit in `data-definitions/annual-transportation-counts/sources.json`. `scripts/prepare_counts_candidate.py` accepts a receipt, unchanged delivery and reviewed normalized annual slice. | Series and per-year CSVs, dictionary, mapping, protocol and change notes. Known holdings cover 2019 and 2021–2026. Projects adopts 1.0.1. The 2026 all-mode and scooter totals are 6,186 and 283. |
| `safe-routes-to-school` 1.3.0 | UDOT plan acquisition and campus review feed the three original layers. The hub matches retained local Brokenspoke/OSM and Utah Bikeways network snapshots to those routes, then packages two companion GeoJSON resources. | Streets Watch adopts the five map layers and provides an optional stress overlay. Its frozen compatibility API keeps its earlier three-layer pin. See [stress protocol](../data-definitions/safe-routes-to-school/stress-method.md) and [recovery](operations/bicycle-stress.md). |
| `annual-at-crash-aggregates` 1.1.0 | `scripts/update_crashes.py` maintains private inputs. `danger_zones.research_reports.crash_report` defines the population. `scripts/prepare_crash_releases.py` prepares the public package. | Annual CSV, dictionary and method. Distinct state crash IDs assigned to Provo with motor-vehicle and nonmotorist evidence. Mode lines overlap. Version 1.1.0 includes the historical archive and a second CSV covering 2018 onward. |
| `provo-bicycle-traffic-stress` 1.0.0 | The citywide producer reconciles street inventories and source-specific stress ratings. | Segment, approach and reference geometry with coverage and method. Streets Watch reviews its overlay against a selected release. [Producer and refresh](#citywide-bicycle-traffic-stress) |
| City annual crash aggregates, four datasets at 1.1.0 | City-filtered portal workbooks feed the shared annual calculation. The ledger selects the city versions for publication. | Springville, West Valley City, Salt Lake City and St. George each have a complete hosted ZIP. [City crash data](operations/city-crash-data.md) |
| Reviewed concern details, export schema 3 | `danger_zones.concern_details` verifies a private release and exports allowlisted enrichment plus accepted PD references and optional reviewed crash summaries and recorded road names by state ID. | A separate restricted handoff with seven field groups and reviewed match bases. Streets Watch imported 30 crashes across seven concerns, including four PD references. |

Counts distinguish observed zero, missing, unresolved and historically unavailable measures. Combined/session totals and source-recorded breakdowns overlap. Historical timing and station correspondence limit comparisons. Version 1.0.0 preserves the original scooter total of 236, and 1.0.1 derives 283 from two observed sessions. Counts CC0 approval covers the defined product. Other products carry their own attribution and reuse terms. [Counts contract](../data-definitions/annual-transportation-counts/contract.md) · [Counts decision](decisions/counts-publication-2026-11-07.md) · [Coverage](../data-definitions/safe-routes-to-school/coverage-1.0.0.md)

Crash intake refreshes UDOT on a normal run, reuses it with `--offline`, and accepts city portal workbooks and PD deliveries on receipt. Source acquisition checks membership/paging and retained hashes. The updater preserves observations, input history, reviewed identities, conflicts and predecessor pointers. Matching policy lives under `pipelines/crashes/src/danger_zones/`, with the registry, catalogs, schemas and reference captures beside it. Report dates, occurrence dates, unknown values and approximate geocoding retain their distinct meanings. [Crash operations](operations/crash-updates-and-recovery.md) · [Producer transfer](history/crash-producer-transfer.md)

For another Utah city, `scripts.prepare_city_crashes` reads a single checksummed city-filtered portal workbook directly into the shared annual nonmotorist calculation. It prepares a private aggregate package with a city-specific dataset ID. The source selection controls coverage, including selected years with zero qualifying crashes. The operator reviews full-year status. This path is independent of Provo's managed collection and needs no local police intake. The ordinary exact-pin promotion, withdrawal and adoption procedures apply per city. The workbook-only flow reproduced the published Provo 1.0.0 annual CSV byte for byte. A synthetic Orem workbook exercises the second-city path. [City preparation and review](operations/crash-updates-and-recovery.md#prepare-another-utah-citys-annual-crash-series)

City-history capture scripts retain checksummed portal workbooks, complete UDOT annual pedestrian/bicycle selections and municipal polygons privately. UDOT annual inventory discovery prefers hosted records for overlapping years and preserves the archive's earlier coverage. The offline report verifies intake receipts and counts distinct state IDs, tolerating only identical duplicate UDOT observations. Reviewed aggregate coverage and event dates live in `data-definitions/crashes/city-coverage.json` and drive the annual crash guide table. Each listed city can have a separate annual-only package and ZIP registered by `scripts.register_city_crashes`. It verifies the exact candidate pin, uses the catalog builder's ZIP routine, preserves immutable versions, and updates the release ledger, coverage and relative repository link. The city builder uses the same annual calculation and package writer as Provo. Starting with city format 1.1.0, a series with pre-2018 coverage also includes Provo’s 2018-onward CSV shortcut. Registration verifies its bytes against the full series before linking the ZIP. Earlier city pins retain their original resources. A fresh clone rebuilt Springville from its checksummed workbook, reproduced its published annual CSV byte for byte, and registered the expanded ZIP and README link locally. This provides a contributor workflow independent of the canonical website checkout. The full catalog derives its hosted ZIP from the same manifest-listed bytes. Publication, withdrawal and consumer adoption follow the existing operations. [City contribution, methods and verification](operations/city-crash-data.md)

The non-motorist series begins in 2010 and the motor-only series begins in 2018. Both cover full years through 2025 and provisional 2026. A recent event date describes the selected records' coverage. The historical map has a separate denominator and source pin. Its mapped groups can overlap in event identity across unreconciled sources, so official annual totals come from the annual package. The standalone fatalities and motor-only datasets are retired. The historical incident-map dataset returned to the Hub catalog with version 1.1.0. Streets Watch serves the public crash and Safe Routes maps. Projects redirects its retired viewers there. The assembler preserves their published packages for pinned consumers and omits these datasets from the catalog through the release ledger’s retired list. [Annual population](history/annual-crash-migration.md) · [Motor-only method](../releases/datasets/annual-motor-vehicle-crashes-without-nonmotorists/1.0.0/method.txt) · [Fatalities](datasets/fatal-crashes.md) · [Incident map](datasets/historical-incident-map.md)

The hub normalizes six historical portal codes into the current enrichment fields. Portal source coverage spans cumulative receipts within each scope. The active collection includes 651 historical Provo observations. Its annual release provides the full series and a checksummed 2018-onward subset. [Historical backfill rules and verification](operations/crash-updates-and-recovery.md#historical-provo-portal-backfills)

Readable crash-map exports use the hub's `danger_zones.crash_labels.export_values` projection at importer build time. Supplied companion labels become base values and separate `_label` fields are omitted. Field-specific codebooks decode absent labels; unresolved numeric codes remain explicitly unmapped. Identifiers, counts, raw observations, normalized analytical code predicates and old published pins retain their meanings. `scripts.migrate_crash_map_labels` migrates an existing minimized Streets Watch snapshot into a checksummed candidate and can adopt it locally after verification, preserving old immutable versions and shared links. It changes section fields only, retains map membership/geometry/filter categories, and requires no credentials or private workbooks. The consumer serves the bundled version without a live hub dependency and accepts both old and new summary field names. [Export contract, limitations and recovery](datasets/crash-export-values.md)

Transit, bike parking/lanes, counters and intersection captures remain research snapshots in canonical BikeWalk `docs/research/transportation-source-snapshots/`. Proposed research lives in `docs/research/TODO.md`. Each new processed hub product needs a defined population, provenance, reuse and disclosure decision, validation and consumer contract.

## Release, approval and hosting

`releases/baseline-pins/counts-*.json` pins the two real counts baselines, while `releases/baseline-pins/demo-counts.json` preserves the two synthetic predecessors. `releases/release-ledger.json` is the ordered approval and withdrawal ledger for additional packages in `releases/datasets/DATASET/VERSION/`. Each catalog release names `/datasets/DATASET/VERSION/datapackage.json` and its SHA-256. Each manifest binds resource names, byte sizes and SHA-256 hashes. Old published versions remain immutable and retrievable until a documented withdrawal. Corrections get a patch, compatible additions a minor version, and incompatible meaning, units or identity a major version. [Counts contract](../data-definitions/annual-transportation-counts/contract.md) · [Ledger](../releases/release-ledger.json)

The collection lead verifies delivery completeness and protocol/mapping. The hub maintainer builds and checks candidates. The release owner approves the exact manifest hash, public fields and reuse terms. Candidate tools produce private packages and differences. Promotion records that approval, copies the reviewed package into `releases/datasets/`, and appends its pin. Counts candidates retain a private row-level review. Synthetic future-release fixtures remain private. Consumer adoption follows separately. [Maintainer operations](operations/maintainer-guide.md)

`scripts/build_catalog.py` reconstructs both real counts releases and synthetic predecessors from pinned Git inputs, then adds approved packages. It verifies package identities, resource paths, sizes and hashes, rejects replacement pins and synthetic candidates, applies withdrawals and writes a new full tree. Dataset builders and tests enforce semantic contracts before approval. The assembler's checks protect approved bytes. It selects current versions by ledger order. Successful output is a new staging directory containing `public/` and `vercel.json`.

Vercel serves that static output. `vercel.json` sets wildcard CORS, CSV/GeoJSON MIME types, `nosniff`, and the historical map's `noindex, nofollow, noarchive` response. The public surface consists of catalog, manifest, resource and complete ZIP downloads. Private tools perform every update. Existing Vercel team allowance and usage are shared with other projects. Review actual usage before promotion or expansion. [Host configuration](../config/vercel.json) · [Hosting evidence](history/static-hosting-proof.md)

From the hub root, using full source history and a fresh destination, the current restore command is

```sh
export BWP_SOURCE_REPO=/absolute/path/to/bikewalk-provo
python3 -B -m unittest discover -s tests/hub -t .
python3 -B -m scripts.build_catalog "$BWP_SOURCE_REPO" /tmp/new-hub-stage
python3 -B -m scripts.verify_public_catalog /tmp/new-hub-stage/public
```

The last command compares local files with the production alias. During a release, compare the staged deployment first with `scripts/verify_public_catalog.py PUBLIC --stage STAGING_HTTPS_URL`. From the assembled staging directory, link to the existing project, run `vercel deploy --prod --skip-domain`, verify all files, hashes, MIME and CORS, then promote that exact deployment. Recheck the stable alias anonymously and record deployment ID, source commit and approved pins. The separate staged deployment permits validation before the stable alias changes. `scripts/build_demo_counts.py` and `scripts/verify_demo_host.py` reproduce the historical synthetic proof. [Promotion procedure](operations/maintainer-guide.md)

For withdrawal, append safe notice/date and dataset/version to `releases/release-ledger.json` and deploy a newly assembled tree. The builder removes that version's files and marks the catalog entry withdrawn, selecting a remaining release when available. The operator checks affected URLs return 404, reviews shared bytes across all versions, handles caches/old deployments and notifies known consumers to remove copies. Historical rollback must honor the current withdrawal list. Hashes detect byte changes. The reviewed repository and approval process establish which pin to trust. [Withdrawal and restore procedure](operations/maintainer-guide.md)

## Complete dataset downloads

The catalog builder also creates a complete ZIP for each available release of every listed dataset at `/downloads/DATASET/VERSION/DATASET-VERSION.zip`. Each archive contains one `DATASET-VERSION/` directory with the exact approved `datapackage.json` and every manifest-listed resource, including data, field definitions, methods, sources, attribution and release notes where supplied. It rechecks resource paths, sizes and hashes before packaging. It never includes unlisted files or private source inputs. Fixed member ordering, timestamps, permissions and compression settings make repeated builds reproducible.

Each catalog release has a `download` object containing the archive's `path`, `bytes` and `sha256`. This additive convenience interface does not change dataset manifests, resource bytes, release versions or consumer pins. Individual resource URLs remain available to existing consumers. ZIP responses use `application/zip`, attachment disposition and the existing public CORS policy. Projects links to these Hub-hosted archives and needs no ZIP library or client-side assembly.

Complete downloads are part of the maintained update process. `scripts.publish_route_update` invokes the shared catalog builder, and the counts, crash and traffic-stress publication workflows assemble through `scripts.build_catalog`. Agents run those entry points; the ZIP contents are derived from each approved manifest rather than a manually maintained archive/file list. A new-release regression adds a supporting detail resource, runs the normal catalog build and verifies its generated ZIP includes the new file while excluding an unlisted private file. The November 11 update-process verification passed all 44 Hub tests and 142 crash tests, with the retained-private-map-receipt fixture skipped in the isolated checkout.

Withdrawn releases and retired catalog entries receive no ZIP in a fresh build. Withdrawal verification must check both resource and archive URLs and honor the current ledger during rollback. The public verifier compares every archive byte with the reviewed build and checks download headers; protected-stage requests use the output directory's Vercel link independently of the caller's checkout. Archive regressions cover single-directory completeness, exact extracted bytes, repeatability, unsafe paths, corruption, catalog checksums, withdrawal and retirement.

## Scheduling and consumer adoption

The macOS LaunchAgent org.bikewalkprovo.safe-routes invokes scripts.monthly_route_review at 7:41 a.m. Mountain on the first of each month. A private external guard requires a clean main checkout. The runner locks the local filesystem, receives current providers using the retained checksummed July archive, prepares a private candidate and independently rebuilds it. Dated logs and review summaries remain under private/candidates. The GitHub review workflow has been retired. Counts follows annual deliveries/corrections and crash updates follow maintainer runs. [Scheduling and recovery](operations/bicycle-stress.md)

Public contributor CI runs both test groups and builds and validates synthetic counts on pull requests. A separate Python 3.11 job tests city mapping with the lightweight city dependencies. Both jobs use read-only permissions, disable credential persistence at checkout and publish no private artifacts. Retained-input skips are visible. Original code and documentation carry MIT terms, while datasets and third-party captures keep their source-specific terms. GitHub enforces a PR review and code-owner approval on main, dismissing stale approvals. Its sole always-bypass actor is the owner @brycepj, who retains direct-push rights and can merge the owner's PRs without approval. CODEOWNERS names that owner for every path. The publisher prepares release bytes for review and promotes only an exact package already recorded on current main. It writes local checksummed backups rather than uploading private receipt assets to GitHub. Publication and consumer adoption remain explicit maintainer actions. [Contribution and reuse](../CONTRIBUTING.md) · [Readiness review](operations/public-readiness.md)

BikeWalk Projects lives in `apps/maps` in `bpj-repos/bikewalk-provo`. Its updater supports the `counts` and `at-crashes` aliases. From that application directory, review a selected annual crash release with

```sh
python3 scripts/hub-update.py status
python3 scripts/hub-update.py stage at-crashes 1.1.0
python3 scripts/hub-update.py apply REVIEW_SHA256
npm test
npm run build
```

Projects independently adopts counts and annual crash chart releases. Its historical incident demo and Safe Routes viewer are retired. Old `/safe-routes`, `/maps/safe-routes`, `/maps` and `/demos/police-incidents` URLs redirect to Provo Streets Watch. Projects retains Safe Routes package metadata for the Data Hub download listing, without hosting map layers or running map adoption.

Streets Watch (`bpj-repos/streets.watch`) owns the public Safe Routes map, its approved five-layer snapshot in `public/data/safe-routes/`, presentation, field validation and `scripts/safe-routes-update.mjs`. Stage checks the public catalog and manifest/resource hashes, records a review digest and feature changes; apply rechecks withdrawal status, staged bytes and current snapshot, preserves a verified backup and swaps the directory. The weekly `safe-routes.yml` workflow prepares a review artifact for an approved newer Hub release using read-only repository permissions. A maintainer applies the reviewed digest locally and opens the normal PR. It never changes a branch or publishes automatically. The separate frozen `/api/safe-routes` adapter stays pinned in `data/safe-routes-legacy/`. App deployment and rollback follow Streets Watch's PR workflow and `docs/SAFE_ROUTES.md`. No private repository credentials or source records are needed by the consumer.

The Hub owns monthly refresh, modeling, receipts and immutable publication. The publisher rebuilds the reviewed candidate and retains local checksummed backups. Release preparation records the package and ledger for review. Promotion requires that exact package on current main and verifies the staged catalog before promoting the Hub deployment. It never changes or deploys Projects or Streets Watch. Its `--projects` path remains the counts source needed to assemble the catalog, not a map deployment target. The legacy `adopt_routes.py` entry point is retained only for historical consumer recovery; maintained adoption is self-contained in Streets Watch.

Concern imports use `scripts/import-concern-crash-details.ts` in preview/apply/rollback modes with the restricted export hash and backup hash. Existing state IDs determine lookup. Per-concern transactions check current history and rollback protects intervening edits. [Concern integration](https://github.com/bpj-repos/streets.watch/blob/main/docs/CONCERN_CRASH_DETAILS.md)

## Tests, recovery and laptop portability

The standard-library root suite covers synthetic release integrity, real counts parity/pins and Safe Routes acquisition and contracts. Set `BWP_SOURCE_REPO` to exercise the real counts cases. The crash suite is separate and requires Python 3.11+ with the exact dependencies in `pipelines/crashes/pyproject.toml`. Install an editable copy into a dedicated environment with `python -m pip install -e ./pipelines/crashes`, or use `PYTHONPATH=.:pipelines/crashes/src` with an existing matching environment. Node is also required for incident public-field validation. To run the producer suite from the hub root

```sh
PYTHONPATH=.:pipelines/crashes/src python -B -m unittest discover \
  -s tests/crashes -t .
```

Private-receipt tests can skip when holdings are unavailable. Record skips with results. The suite covers parsing, source matching, normalized/derived agreement, enrichment and public candidate checks. Recorded migration evidence includes 133 passing producer tests, two identical incident builds, corrupt-input rejection, 23 Projects JavaScript and three Python adoption tests. The closeout also records 24 passing real-data desktop/phone/tablet cases and production smoke checks. The November 8 review ran all 16 root tests with real inputs, reconstructed 80 public files, and confirmed the six current versions and pins against the anonymous production catalog. Live migration/browser evidence is maintained in [completion.md](history/hub-migration-completion.md).

There are three recovery levels

| Recovery target | Retained material and procedure | Verified limit |
|---|---|---|
| Serve approved releases | Full hub and canonical BikeWalk Git histories, pinned counts blobs, `releases/datasets/` packages, ledgers and `scripts/build_catalog.py`. | Clean-checkout and independent-agent builds have been exercised on this host. Ordinary assembly uses Python/Git and avoids crash-environment dependencies. |
| Rebuild Safe Routes from source | Local private/backups/github/source-receipts-safe-routes-20261107/, checksummed archives and `scripts/safe_routes.py prepare`. | Authorized private-workspace access is required. The maintainer guide lists archive hashes. At public launch, the original release assets remained in unpublished drafts and the historical Actions artifacts were removed after verified local retention. A same-disk restore has been verified. Independent backup coverage remains unverified. |
| Replay crash intake and historical detailed products | Restricted crash recovery archives, inventory/verifier, current operational tree, receipts, policy and dependencies. [Crash recovery](operations/crash-updates-and-recovery.md) gives exact restore roots, manifest pins and rollback commands. `data-definitions/historical-incident-map/historical-v1/receipt.json` supplies the source-free historical map recipe. | Independent-agent recovery used this machine and existing OS account. A clean clone at a different path reproduced all 14 map inputs, the package and full public tree. A separate human and off-machine recovery were explicitly deferred. The cutover archive needs supplementation for subsequent intake. |

Routine crash writes enter through `python -m scripts.update_crashes`, with `--offline`, `--portal-workbook`, `--police-input`, `--reviewed-matches` or `--rollback` as documented. The active pointer is under `private/active/crashes/collection/datastores/combined-incidents.json`. Update and rollback share a filesystem lock, verify predecessors and retain audit records. `scripts/review_crash_receipt.py` compares the new pin against both published annual packages and the concern export last adopted by Streets Watch. Keep failed candidates for diagnosis and retain the last verified pointer. [Crash operations](operations/crash-updates-and-recovery.md)

The managed release records its producer commit and fingerprints inputs, matching policy and tools. `danger_zones.update_incidents.tool_hash` covers an explicit module list, three incident catalogs and `pyproject.toml`. The source registry YAML and reference captures require separate review because they sit outside that file list. Preserve the full checkout and retained evidence when reproducing a private release. [Fingerprint implementation](../pipelines/crashes/src/danger_zones/update_incidents.py)

Portability currently needs operator work. The maintained updater and receipt reviewer select stable workspace locations through danger_zones.config. Ignored config/paths.local.json can override the defaults. Historical origins and their relative destinations are retained in private/active/crashes/path-map.json, backed up with the workspace. Recovery uses the pipeline module's repeatable `--restore-path ORIGINAL_ROOT RESTORED_ROOT`, optional `--restore-root WORKSPACE`, and explicit data roots to resolve immutable historical references. The pinned dependency list supplies reproducible versions, while setup still requires repository and archive access. Local `fcntl` locks coordinate processes sharing one filesystem. Administrators on separate laptops need an agreed writer/promotion owner to avoid divergent active state.

## Safe Routes source refresh

The local monthly or manually invoked runner acquires the upstream datasets and current Brokenspoke image into a private run. The local monthly runner drives acquisition, candidate preparation and independent rebuild. Actual model inputs, comparison vintage, new source digests, regional fallback calibration evidence and native values are tied to the candidate. Separate private diagnostics identify unrated geometry worth checking. Receipt-based rebuilds use seven decimal places for new derived line/point coordinates to make hashes portable across supported projection builds. Historical published bytes remain immutable. A successful review retains evidence in a dated private directory. The candidate path and manifest pin identify release preparation and Hub promotion after owner review, with checkpoints and local checksummed backups. See [operations](operations/bicycle-stress.md).

## Citywide bicycle traffic stress

The separate `provo-bicycle-traffic-stress` producer captures complete Provo and SGID street inventories and verifies checksummed retained OSM, published PFB, local Brokenspoke and Utah Bikeways inputs. `pipelines/traffic_stress` owns eligibility, shared-node topology, directional matching, deterministic precedence and native disagreements. It reuses route-stress projections and geometry helpers. Every applicable conflict selects one observation, with PFB winning equal or mixed published evidence. Local Brokenspoke fills gaps. Utah asymmetric scores remain whole-line observations. A tested original Furth Table 6 evaluator requires complete movement evidence; the first source-only pilot applies no unsupported Furth ratings.

The public package contains segment and approach GeoJSON, supplemental geometry, published reference linework, boundary, source register, coverage, dictionary and method. Private raw street inventories retain source attributes and model receipts. Five-meter matching introduces boundary approximation; supplemental overlap is a screening measure. Physical reference length and direction-length have different denominators. Degree-three OSM nodes define reference approach eligibility. Published BNA source junctions and unmatched rated line portions retain separate source_network selections and separately reported coverage; additional local inventory has unspecified direction until topology/access can be corroborated. The initial pilot has no independent field/rider validation or local-attribute model injection.

Manual capture and prepare commands create private candidates. Rebuild/hash checks, both test groups, exact release review, immutable ledger/catalog promotion, withdrawal and recovery follow existing hub operations. Streets Watch independently verifies a pin, reproduces its published-reference overlay and reviews combined changes. Its importer owns speed/lane filtering and node display deduplication. Adoption preserves crash details, immutable shared views and offline runtime. See [maintenance](operations/traffic-stress.md).

### Citywide dependency refresh

`scripts.refresh_traffic_stress` orchestrates current PFB metadata/ways, Geofabrik PBF, the Provo boundary and complete city/SGID/Utah Bikeways envelope captures. It accepts a retained verified receipt for dated intersection inventories and approved model settings. Provider edit stamps permit reuse only for the same source URL and extent with verified bytes. Missing edit stamps require recapture. Optional intersection refresh acquires all three public inventory layers. The citywide extent is independent of the school-route extent.

`pipelines.traffic_stress.refresh` extracts complete OSM ways using osmium in the approved image, parses only reference highway geometry/tags and retains shared node identities. It rejects missing way nodes. Immutable cache entries bind extraction to PBF/boundary/image/tool hashes, and model output to those data plus database digest, speed and model/runner tool hashes. Each recipe has a filesystem lock. Interrupted production never writes a cache receipt. Cache-hit bytes are verified, and corruption stops processing. The existing Safe Routes model runner owns UUID-scoped container/database cleanup.

Acquisition checkpoints, immutable canonical receipts and private review reports distinguish source acquisition, processing, candidate preparation and publication. Resume rejects changed inputs, baseline, version or tools and verifies existing package bytes. Reviews compare coverage and native selections while exposing identity/geometry churn. A new upstream analyzer is reported for deliberate adoption; routine data refresh retains the approved digest. Source failure leaves approved public pins available. These manual commands add no independent schedule and perform no automatic public/consumer promotion. The operations guide documents bootstrap from the private archive, recovery from partial acquisition/processing and exact-pin review.

November 10 verification includes a cold live acquisition/extraction/model run, verified cache reuse, unchanged resume pin, byte-identical independent rebuild of all 11 package files, 40 hub tests and 143 crash tests. Optional intersection acquisition has unit coverage but has not been run against the live endpoints. Refresh candidates remain private; the public 1.0.0 package and consumer pin remain unchanged. See the operations guide for the retained verification runs and their limits.

## City crash publication and mapping

City ZIP registration updates the repository table. To host a city version publicly, add its approved dataset ID and version to `publicCityReleases` in the release ledger, assemble the catalog and verify the staged and promoted downloads. Projects links the four published 1.1.0 city ZIPs in a collapsed section of its [Data Hub catalog](https://projects.bikewalkprovo.org/data-hub#utah-city-crashes).

The annual crash guide city table uses the release ledger’s publicCityReleases selection for city-prefixed download links and excludes withdrawn versions. Provo uses its original approved, non-withdrawn annual-at-crash-aggregates product, whose ID predates the city-prefixed products. Coverage counts describe source captures and can be newer than a linked release. Generated annual summaries outside that selection retain their coverage rows with “Not yet available.” Both city registration and capture-history reporting use the same renderer, so refreshing coverage cannot reintroduce summary-only links.

### Portable city crash mapping

The city workbook reader in danger_zones.city_history validates source hashes, exact table headers, unrestricted filters, city/date/year selection and state crash identities. The annual producer and new city point exporter share it and the existing crash_modes rule. danger_zones.city_map projects one minimized feature per qualifying state crash, preserving source-qualified identity, local event date, crash severity and mode flags. Coordinates use WGS 84 longitude/latitude rounded to four decimals. Missing and invalid coordinates are counted rather than invented. The annual population includes qualifying records without map positions.

scripts.export_city_crashes writes a fresh private candidate with GeoJSON, dictionary, method and manifest and derives the complete ZIP through the maintained catalog ZIP builder. It does not register or publish a release. scripts.demo_city_crashes generates a synthetic city workbook and invokes that same path offline. QGIS and MapLibre instructions are in the city mapping guide. The point contract records source-specific rights and disclosure limits.

City preparation, export, demo, registration and history commands expose --json results with input/output paths, hashes, coverage, exclusions and a following command when available. Validation failures return structured errors and a nonzero exit. Existing human command output remains available. Registration retains its atomic writes, lock and immutable-pin checks.

requirements-city.txt installs openpyxl, defusedxml, jsonschema and PyYAML, plus timezone data on Windows. Catalog validation and date parsing keep their shared implementations. Source inventory imports pyarrow and its adapters only when invoked; geodesic reconciliation and UDOT geometry reporting similarly defer their GIS dependencies. Full producer dependencies remain pinned in pyproject.toml. The existing crash updater fingerprints changed source modules and can require re-evaluation on its next receipt. This change does not update active private pointers or published dataset bytes.

## Public source launch, November 11, 2026

The Hub Git repository is publicly readable and forkable. Branch/code-owner review restricts other contributors while @brycepj retains direct-push and unrestricted merge rights. Existing private source archives remain in four unpublished GitHub draft releases; anonymous release/asset checks verified they are hidden. Seven historical private Actions runs/artifacts were removed after verified local retention, as the owner requested. Secret scanning, push protection, dependency alerts and private vulnerability reporting are enabled. Raw private workspaces remain ignored. Upstream reference material retains its original terms and falls outside the MIT grant for original code/documentation. The readiness record preserves verification limits.

## Retired event crash classification

The owner retired the BYU football, men's basketball and Stadium of Fire derivations on November 11, 2026. Active code and definitions no longer include the event matcher, event fields, calendar capture, access geometry, workbook builder or event queries. The ordinary offline crash updater reconstructs groups and enrichment from retained observations, creating a new private release with the supported fields. Historical immutable releases and Git history retain their original bytes. Source records and independent consumer pins continue through their existing ownership and adoption contracts.

The experimental source captures and review evidence are retained privately under `private/archive/2026-11-11-retired-byu-event-study`. The event experiment produced zero confident matches under incomplete historical timing and geography. That finding is inconclusive about event-related crashes. Future contextual analysis should be scoped as a new proposal with explicit coverage and validation.

## Prioritized future improvements

These proposals follow the verified implementation above. Default to existing tools, static files and zero incremental service cost. Each item needs its own scoped change and evidence before adoption.

The December 4 [citizen data hub research](research/citizen-data-hub-opportunities.md) records owner-selected exploration of traffic volumes, parking, transit access, housing affordability and regional transportation investment. It preserves dated source/schema observations, possible shared measures, consumer applications and unresolved coverage/accounting questions. These remain proposals: documentation adds no acquisition job, transformation, dependency, dataset contract, hosted service, release or consumer adoption. Future implementations follow the existing ownership and publication boundaries and need their own source receipts, reviewed definitions and verification.

| Priority | Proposed improvement | Yield and concrete acceptance check |
|---|---|---|
| 1 | Retain a current off-machine crash backup in an owner-approved private location, with checksummed inventory, producer commit and access instructions. Extend the existing recovery runbook and rehearse with a second authorized admin/agent on another laptop. | Addresses the largest recovery dependency. Restore current intake, reviewed links and historical map inputs into a new path, reproduce approved pins offline, repeat a receipt and roll back. Verify permissions and backup retrieval as part of the drill. |
| 1 | Finish the cross-laptop bootstrap and access rehearsal using the stable operational roots and explicit path mappings implemented in the filesystem migration. Document writer handoff between administrators. | Removes maintainer-home-path assumptions. Two arbitrary checkout locations should run the same offline fixture and select the same verified pin. Preserve original receipt paths and manifests as evidence. |
| 1 | Extend the existing contributor checks with a deterministic full catalog restore where authorized inputs are available. Add compact source/check/release status to the existing maintenance record and use workflow failure notifications. | Catches broken builds and missed checks before promotion. Exercise corruption, predecessor pins and withdrawals, report unavailable private fixtures, and retain approvals/evidence beyond the monthly artifact window. Reuse authorized inputs and review current Actions allowance first. |
| 1 | Review the complete producer dependency/configuration fingerprint, including source registry and reference captures used by parsing and derivation. Extend the existing fingerprint and focused regressions where needed. | Makes changed interpretation trigger re-evaluation on repeated input. Change a relevant definition or source configuration under a fixed receipt and verify the updater recomputes or rejects it, with an explicit review before public release. |
| 2 | Add concise consumer examples and a tested public download verifier using the current manifest/resource contract. Record known consumer contacts, adopted pins and withdrawal acknowledgments in a private register. | Helps spreadsheets, Python/R and GIS users adopt safely and helps operators reach adopters. A fresh consumer verifies a selected pin, reads a documented subset and rejects a corrupted resource. Explicitly state schema support, missingness, citation and source terms. |
| 2 | Add reviewed static subsets or compact encodings when consumer demand justifies them, generated from the same approved records with parity tests. | The incident package is about 17.3 MB, so 10,000 complete downloads are about 173 GB before overhead. Measure requests and transfer, then consider year/area subsets or a slim map resource. Evaluate Parquet for analytical consumers and XLSX for a requested workbook experience. Retain semantic versions, pins and disclosure review. |
| 2 | Strengthen approval records and promotion coordination as the admin group grows. Tie manifest hash, reviewer, producer commit, source receipt, deployment and consumer changes together in the existing Git/runbook process. | Makes a second agent's work reviewable and prevents competing promotions. Rehearse handoff and failure recovery with two admins while keeping one active private writer and a recorded stable deployment. |

Consider a hosted query endpoint only after concrete consumers need queries that versioned downloads and static subsets cannot serve economically. Any future service needs its own access, cost, disclosure, availability and recovery design. Current evidence supports further consumers through the existing file contract first.

### Agent workflow review, November 8, 2026

Review of recent Bikeways acquisition, incident-map migration/recovery, crash-receipt comparison and Projects adoption found repeated work in locating the correct artifact, following provenance, assembling arguments and determining which checks remain. The following proposed tools would make those steps explicit and reproducible. Their names describe future entry points.

| Priority | Repeated agent decision | Proposed automation and existing foundation |
|---|---|---|
| 1 | Which repository, dataset copy and command apply? | A `hub_status.py locate DATASET --role ROLE` command resolves research capture, operational collection, approved release or consumer adoption. Return verified paths, pins, coverage, supported commands and missing prerequisites from existing registries and pointers. Keep machine-specific roots configurable and derive hashes from authoritative files. |
| 1 | How do I acquire, inspect and preserve a complete source? | A maintained `capture_source.py` with capture, inspect and resume operations produces raw responses, request parameters, completeness checks, field profiles and a checksummed receipt. Reuse `arcgis.fetch_layer`, snapshot-manifest helpers and `field_inventory.profile_field`. Resume only pages whose request identity and bytes verify. Make scope explicit. The existing `pipeline.import_ugrc_bikeways_lts` filters to the Provo city label and normalizes data, while the recent research capture retained statewide source responses. |
| 1 | Which baseline export and outstanding cases belong to this delivery review? | Extend `scripts/review_crash_receipt.py` to consume a recorded consumer-adoption receipt containing the exact previous export, hash and watchlist. Reuse its existing annual-package and concern comparison. Missing or stale baselines become explicit blockers. |
| 2 | Which source records and rules explain this crash or displayed value? | Extend `query_incidents.py` with exact source-qualified ID lookup and explanation output. Follow retained observations, accepted match evidence, definitions and release references. Include recorded product membership or exclusion reasons where available. |
| 2 | Which release checks remain before completion? | Persist a release-verification report tied to exact commits and manifest pins. Reuse `scripts/build_catalog.py`, `scripts/verify_public_catalog.py` and consumer checks. Record each required check as passed, failed, skipped or pending with its evidence location. Include predecessor preservation and withdrawal checks. |
| 2 | Which archive, recipe and path mappings reproduce this product? | A maintained recovery command verifies the archive, restores into a fresh directory, resolves historical paths, rebuilds and compares the expected package. Reuse existing restore-path handling, inventories and the tracked historical map recipe. Return a recovery report with unresolved prerequisites. |

Discovery, source capture/profiling and review-baseline resolution are the first implementation candidates. Several required primitives already exist. The hub registry names a Bikeways importer and `pipeline.py` implements it, while `pyproject.toml` currently installs only the crash updater entry point. A command index should report actual callable capabilities and scope. Research receipts should carry a source identity that allows discovery alongside operational manifests.

Use Projects' `hub-update.py` staging behavior as the interaction pattern. It verifies inputs, records a review digest and prints the exact apply command. Maintained hub commands should return structured `inputs`, `outputs`, `checks`, `blockers` and `nextCommand` fields, with command arguments represented as an array. Each operation revalidates referenced pins and current state before writing. These outputs can remove repeated argument construction and interpretation of prose logs. New definitions, disclosure decisions and disputed matches remain explicit review decisions supported by evidence.

These proposals came from the November 8 workflow review. City commands now provide structured results for city-specific workflows. The cross-dataset tools proposed above still need implementation and benchmarking.

## Persisted darkness and school context

The private crash updater now adds group-level reported darkness and school arrival/dismissal classifications under `enrichment.context`. Source lighting is aggregated with explicit category conflicts. A versioned campus/bell/calendar register feeds the 402-metre and 30-minute school matcher. The updater's producer fingerprint includes both the classifier and register, so corrections regenerate saved fields through the existing immutable private release and atomic pointer workflow. Structured queries read `darkness`, `school_context` and `school_id` from those saved results. The existing concern export retains its allowlisted field groups. No new service or schedule is required. Public packages and consumer adoption continue through their existing pins and release procedures.

The school register records dated campuses and schedules, source links, closure/exception dates and historical inventory coverage. Historical gaps produce explicit unknowns. Release enrichment audits compare yearly results and two radii before acceptance. The [field contract and evidence limits](datasets/crash-darkness-and-school-context.md) describe the initial coverage and source discrepancies. New versions of school evidence are reviewed in Git and rebuilt with `scripts.update_crashes --offline`. Prior private releases remain available for recovery.

The [Provo crash street membership dataset](datasets/crash-street-membership.md) publishes a minimized street join for the pinned Streets Watch map. Its manifest binds the consumer snapshot and street inventory. Catalog assembly, immutable downloads, independent consumer adoption and ledger withdrawal follow the shared release workflow.

The [crash occurrence-time package](datasets/crash-occurrence-time.md) binds the same map snapshot as street membership. The Hub derives local weekday and minute from occurrence evidence and publishes minimized rows by crash ID through the shared ledger and catalog. Consumers adopt the joins independently.

## Provo intersection reports

The Hub owns the versioned roster subset, reported split normalization and observed cycle boundaries. Consumers own replay and map interfaces. See [the contract](../data-definitions/provo-intersections/README.md). Refresh by preserving dated raw responses, creating a new immutable version and verifying the catalog under the standard promotion and withdrawal procedure.


On November 15, 2026, the Hub rebuilt the changed city annual series from verified portal workbooks through November 13 and refreshed the city coverage table from the 2018–2026 UDOT layers. The refreshed Safe Routes and citywide stress packages use the November 14 Utah OSM extract. Occurrence time and street membership 1.1.0 are keyed to crash snapshot `d0e5f1c9fdbeca56cb71e14b78c0b890570c7ed3fbfedb61c3f48ce5cb725095` from the private reconciled collection and retained map build. Street membership also verifies the traffic-stress 1.1.0 manifest. These joins require matching crash IDs and the exact snapshot pin. The intersection release adds a November 13 observation window for the original cohort. Consumer adoption is independent.

The active crash update omits bike-lane parking assessments. The Hub withdrew incident-map 1.1.0 on November 15, 2026 and serves the field-free 1.0.0 pin.

Reviewed crash summaries are an optional private group enrichment. The updater retains checksummed review packets, matches state IDs to unique groups, and binds the reviewed text to source observation fingerprints and reviewed link evidence. Rebuilds carry matching summaries forward. The enrichment audit identifies entries requiring a new review. The v3 concern export includes reviewed prose from the pinned release only for unique state IDs. Its reported factors can carry an earlier Portal release ID and manifest hash when a recognized workbook omits an entire previously delivered rollup row. Both release checksums, group identity, observation identity and enrichment rules must match the expected inputs; the exporter combines the earlier Portal reading with the other sources in the adopted release. Consumers adopt that export separately and retain the association between each concern and its crashes. See [reviewed crash summaries](operations/crash-updates-and-recovery.md#reviewed-crash-summaries).

The Hub agent serves summary requests by source ID from the managed AT collection. Its batch command prepares one structured evidence file per uniquely identifiable group and reads one independently authored result per assignment. Completed summaries can be retrieved by state ID or police case number. A coordinator verifies unchanged source evidence and prior wording before applying the batch with the existing updater. Police-only groups use their source-qualified report ID. This workflow uses local files and the existing agent session. Consumer writes, UI adoption and public export are separate from private Hub updates.

### Bike parking candidate

The [bike parking contract](datasets/provo-bike-parking.md) documents a private versioned candidate from Provo City GIS, its archived and current ID reconciliation, allowlisted point fields, and the pending redistribution decision. Projects tests an explicit local pin. The public ledger and scheduled jobs do not include this candidate.

Routine crash updates now include a required summary stage in the maintained wrapper. Intake still uses the locked immutable-release pipeline. The wrapper prepares resumable, single-record evidence assignments for missing or invalidated summaries and returns exit code 2 until the updating agent writes, reviews and applies the nine fields. It does not invoke a model service itself. The summary status command gates the documented consumer handoff; unresolved identities are separately disclosed. Rollback and published pins retain their previous behavior. See [the required summary stage](operations/crash-updates-and-recovery.md#required-summary-stage).

The November 17 refresh prepares annual crash 1.1.2 and map street/time joins 1.1.1. The annual series gains one 2026 cyclist crash; the mapped population remains 1,358 because that crash already existed in the county reference. The new managed record has a reviewed nine-field summary. The [refresh record](operations/crash-updates-and-recovery.md#november-17-2026-refresh) records source coverage and verification limits.
The November 11 local extension adds a lighting-specific `darkness.category` and any-participant `youngChild` flag under the saved group context. The first retains lighted/unlighted/unknown-lighting distinctions with explicit conflict handling. The second uses normalized person ages with an inclusive 12-year cutoff and source completeness. Queries and release audits read the saved fields. `crash_labels.export_darkness` shares the classifier with the minimized map projection. `scripts.prepare_crash_map_lighting` prepares a new consumer candidate from an existing checksummed minimized snapshot and uses the established local adoption/recovery helper. The owner requested a local Streets Watch preview before publishing, so this extension and the new map pin remain local pending review. [Rules and evidence](datasets/crash-darkness-and-school-context.md#lighting-categories-and-young-children).


The local crash-context extension also persists `bikeLane`, requiring cyclist/conveyance type and a bike-lane position on the same person row. Source-result merging is shared by the private producer and minimized person projection. The maintained preview preparer now includes both `youngChild` and `bikeLane` on map features/details, while retaining its existing command/adoption interface. The consumer's dropdown and tests consume those saved values. A separate thread is implementing streetlight acquisition and inclusion within the crash dataset. A separate Streets Watch thread is planning arbitrary field/value filtering. Both retain the owner's local-preview publication hold. [Bike-lane and export contract](datasets/crash-darkness-and-school-context.md#bike-lane-involvement-and-map-person-flags).


### Complete crash-map summary intake

All crash-map records now pass through the managed Hub collection and reviewed-summary workflow. A pinned `--map-records` receipt promotes explicitly selected nonmotorist observations from retained county Portal references, preserving source receipts and the normal matching, enrichment, invalidation and rollback paths. It does not bulk-import county records or redefine official annual membership. Ambiguous state IDs receive independently reviewed group-qualified summaries; identity uncertainty remains explicit. Consumer adoption validates every mapped source-qualified record against a single reviewed Hub group and fails on incomplete coverage. Map-only workbook and historical append paths now reject unmanaged in-boundary records instead of bypassing the Hub. The bundled brief projection and maintained current-map test protect publication. Existing public snapshot bytes remain immutable.

The live-data lighting, young-child and bike-lane transformations are now included in the maintained mainline producer, preserving existing context when this intake is rebuilt. Private rehearsal and before/after receipts accompany the repair; no new hosted dataset or runtime service is introduced.


### November 20 crash refresh

Annual crash release 1.1.3 incorporates the November 20 Portal receipt (selected through November 18), two new managed groups and revisions to two existing observations. Source-qualified fingerprints detect substantive corrections, the change report lists affected fields, and stale summaries return to the required review stage. Earlier immutable releases remain available. The separate hosted UDOT coverage capture reaches November 17, while routine managed UDOT acquisition still targets the archive service; hosted capture coverage must not be equated with managed intake. See the November 20 operations record for the resulting annual counts, producer compatibility verification and concurrent consumer handoff.

The coordinated November 20 map refresh produces street membership and occurrence-time packages 1.1.2 bound to its refreshed base-map pin. Annual1.1.3 and both joins ship through one verified catalog build; the consumer retains independent adoption and immutable prior snapshots.

### Hosted UDOT adapter

The routine UDOT acquisition path now discovers hosted and archive annual layers, preferring hosted coverage for overlapping years and retaining archive-only history. Raw inventories, requests and responses remain immutable; normalization maps hosted aliases and corroborated local event-time encoding into the existing source-qualified UDOT observation schema. Identical provider duplicates collapse, conflicting duplicates fail, and unchanged semantic observations retain their prior review basis despite provider bookkeeping or reprojection noise. The normal locked updater still owns reconciliation, source correction reports, summary invalidation, publication handoff and rollback. Hosted outages are explicit failures. Consumer pins and the Portal-based annual population remain separate contracts; see the acquisition runbook for adapter evidence and release verification.

The verified hosted refresh produces `incidents-b6b4b9f69f231f801437`: 1,921 managed groups, all with reviewed summaries. It adds 251 UDOT observations (126 corroborate existing managed groups), revises 372 existing observations and adds 125 managed groups across the retained acquisition extent. All 1,796 prior group IDs and 87 reviewed police links remain. The municipal map adds only the four requested November crashes, reaching 1,363 points. Its street and occurrence-time joins are 1.1.3. The Portal annual series reproduces all 17 rows at 1.1.3 unchanged. A subsequent offline update returns unchanged and summary-ready. Shared state ID 823823905 remains two independently summarized groups; uncertain matches are not forced.

### Provo City road-segment crash associations

The dependency stage in `scripts.update_crashes` captures Provo City Parcel/FeatureServer/0 through the maintained complete-ID street acquisition helper before online intake. After normal reconciliation and the summary-ready gate, `scripts.crash_road_segments` rebuilds a companion package for every managed nonmotorist group, using original positions and recorded road evidence. It runs on offline/no-op updates too. The municipal boundary comes from the current approved boundary resource; PeopleForBikes road geometry is not the backbone. `danger_zones.road_segments` owns the shared matching, metric length, conservative endpoint topology and explicit uncertainty rules.

The package carries the complete City segment inventory, original geometry, all reviewed source attributes except the staff-editor identifier, original field aliases/domains, zero-crash eligible segments and one assignment/status per managed group. Raw crash observations remain private and unchanged. Private police identifiers/wording are excluded. Interior crossings require corroborating crash junction evidence before assignment; missing City grade stays unknown. Source IDs and computed endpoint/physical-geometry keys have explicitly scoped meanings. Current source attributes are not historical crash-date facts.

Full source/metadata, crash, boundary, rules and tool fingerprints trigger deterministic rebuilds. Locks, verified immutable output and atomic candidate/source pointers preserve the last good association on failure; a summary-incomplete or stale candidate cannot be adopted. Online capture precedes summary handoff so later offline summary application uses that same road receipt. Split, merge, renumbering and geometry/length changes are reported with full reassignment, not guessed identity inheritance. Publication uses the existing approved ledger, catalog/ZIP builder and staged/live verifier; consumer pins remain independent. The [contract](datasets/crash-road-segments.md) and [operations guide](operations/crash-updates-and-recovery.md#provo-city-road-segment-dependency-stage) define reproduction, disclosure, coverage, mileage and recovery limits. No time-based automation or corridor aggregation is introduced.

Candidate preparation also generates and verifies the complete ZIP using the existing catalog archive routine. Update arguments are validated before acquisition, so help and invalid combinations never download sources. The road-segment implementation remains an unapproved candidate pending release review; it has not changed any published pin.

November 21 candidate verification (not a release approval): all 1,921 managed groups have one assignment row; 232 are matched, 939 ambiguous, 745 unmatched and five missing-location. The inventory retains 4,510 City source segments, including 4,484 eligible lines and zero-crash roads. Eligible distinct source-line length clipped to Provo is 627,936.752 metres, including private roads. The four November additions all remain ambiguous. Twelve real source-geometry samples exposed 119 initially matched source-classified intersections; the corrected rule retains their original junction classification and excludes them from single-segment matches. This review is not independent ground-truth validation.

Verification passed 55 Hub tests and 210 crash tests (one unavailable historical fixture skipped), including synthetic divided roads, parallel paths, grade-separated crossings, source-classified junctions, dependency changes and failure preservation. An independent full-data rebuild reproduced the manifest and complete ZIP byte for byte; repeated preparation returned unchanged. A private catalog rehearsal reproduced the same ZIP. With the search radius reduced from 25 to 15 m, matched coverage fell from 232 to 229; increasing candidate separation from 8 to 12 m also reduced it to 229. Thresholds remain explicit screening policy, not an accuracy estimate. Hosted staging/live byte and header verification remains pending publication authorization. No release ledger or consumer pin changed.

### Completed intersection and segment candidate (November 21)

This supersedes the earlier segment-only candidate. Rule 2 assigns one intersection or segment identity per resolved crash and supplies all intersection approaches as contextual links. City junction topology is supplemented by the latest approved UDOT ATSPM roster, whose manifest/sites hashes are dependencies of every normal and offline update. Ramp meters are excluded; provider identities retain City junction geometry where linked and original provider coordinates separately. All normalized names, explicit alias corrections, matching evidence and exception reasons travel in the same manifest-listed ZIP. Unlocated and outside-Provo records remain distinct from the located Provo denominator. Reviewed map-eligible police geocodes may contribute recognized City road names without exporting private addresses.

The final candidate contains 1,225 matches among 1,363 located Provo groups: 956 intersections and 269 segments. All four November additions receive intersection identities. Of the earlier 180 road-name failures, 98 now match, 43 remain ambiguous and 39 remain unmatched. Four segment assignments and three intersection assignments use explicitly labeled location-only evidence. There are 138 located Provo exceptions, plus five unlocated groups; 553 outside-Provo groups are excluded from this review denominator. The exception resource separates 57 recognized-road/location disagreements, 39 unresolved intersection cases, 12 position offsets, 12 competing geometries, eight private-geocode reviews, four off-road/parking descriptions, four unrecognized descriptions, two unresolved-identity groups and five missing locations. Every exception was reviewed against its source description, nearby City roads and named-road distance; unresolved evidence was not silently converted to a nearest-road match.

Verification passed 219 crash tests (one unavailable historical fixture skipped) and 55 Hub tests. An independent rebuild reproduced the manifest and ZIP byte for byte, an unchanged run returned unchanged, and a private catalog rehearsal produced the same archive. All assignment references, exact-one-identity constraints, exception membership and private-address exclusions passed. Twelve source-geometry plots were inspected, including the four additions, alias repairs, conflicting positions, long intersection offsets and location-only assignments. This is source-evidence verification, not field validation. The feature branch remains unmerged; no ledger approval, public deployment or consumer pin changed. Staged/live download headers remain unverified until publication is authorized.


### Intersection and segment publication (November 21)

The owner authorized publication after PR #3 merged. Release `provo-crash-road-segments` 1.0.0 registers the exact verified candidate, manifest `dc1d88b7a79435697b1b0c0fe9daf032a212de4365cc3abbeefeb403f5b54573`, in the approved ledger. The earlier candidate and merge holds above are historical. Immutable resource bytes and the candidate-era method record remain unchanged. The standard catalog builder packages the release; staged and live checks gate promotion and consumer adoption. PSW independently adopts the public pin. Publication evidence is recorded in the maintainer guide.

### Crash pipeline reliability and consumer preparation

The routine updater checks producer ancestry before acquisition and returns one structured result, including partial completion and review blockers. Parsed Portal caches depend on parser/conversion/catalog versions; changed versions replay retained receipts before reconciliation. Each collection record retains its selected source receipt, independently of the broader lookup's precedence. Source fingerprints include time precision/date meaning, and legacy reviewed-summary bases migrate only against verified unchanged evidence. Summary review remains a required stage.

Receipt comparisons cover semantic additions, removals and every concern field. The existing review command can also prepare street and occurrence packages for a checksummed map archive. Occurrence 1.2.0 adds local dates and indexed state/person/vehicle facts for the existing map and dashboard consumers. Consumers validate pins and prepare their own summary/filter views at adoption. Hub field export reads derivation rules once per export instead of per crash. Original source records, immutable releases and earlier consumer archives are preserved.

Verification on November 22: real replay preserves group/link membership and annual totals; 79 precision corrections passed summary review, with 74 wording changes. All 1,363 map records have reviewed briefs. The minimized label migration now matches persisted context for every mapped record, correcting 22 known-negative bike-lane flags. Prior concern export objects match exactly after rules reuse; a measured export decreased from 8.8 to 1.7 seconds. Street/time 1.2.0 and road 1.1.0 are published with all 611 catalog files verified.


### Hub-owned crash road enrichment

The road dependency stage now materializes the assignment and feature-metadata join in public `crash-records.json`, and writes a separate private full-record view with `enrichment.roadLocation`. The structured stage result identifies the private path, checksum, source collection checksum and package pin. Both views rebuild after the summary gate on normal/offline updates and preserve source evidence and reviewed wording. Public catalog assembly includes only manifest-listed minimized resources, never the private enriched collection. Consumers reuse Hub identities, uncertainty and road metadata; their application-specific labels and aggregations stay local. See the [record contract](datasets/crash-road-segments.md) for field meanings and adoption checks. New outputs require focused integration tests and a retained-source full-data rehearsal before adoption; publication and consumer adoption remain separate steps.

### Resumable crash preparation and complete consumer adoption

The routine installed CLI delegates to the maintained Hub wrapper. `scripts.coordinate_crash_update` coordinates existing acquisition, intake, summary assignments, receipt comparison, package preparation, publication and independent consumer commands. A private run freezes source and producer hashes and checkpoints stage results and outputs. Changed checkpoints fail closed; interrupted attempts are retained. Reviewed summary completion can resume the run, while changed reporting after preparation requires a new run. Explicit package versions are checked against published pins; the coordinator reuses published versions for unchanged snapshots and defaults changed snapshots to the next patch.

Streets Watch owns complete staged view preparation and a checksummed adoption receipt. Its existing builders generate all map companions before current files change. Activation verifies public packages and compare-and-swaps recorded before/after file hashes under the consumer lock, with the map pointer last. Retrying an interrupted installation repairs only that reviewed set and preserves concurrent edits by failing on mismatches. This is a recoverable checkout operation; the ordinary application deployment publishes the completed tree. Concern data uses its existing preview, transactional apply and rollback commands. Live verification records actual map and concern adoption separately from preparation and publication. Projects keeps unchanged annual pins; changed annual results reuse its existing annual stage/apply adapter and require live release-pin verification. No new hosted service, scheduler, summary approval service or off-machine backup is introduced.

November 22 publication verified all 653 catalog files. Consumer PR #369 merged and deployed; the coordinator verified 1,363 mapped crashes and all 13 updated concern histories in production. Real-data interruption/recovery and repeated zero-change adoption passed. A fresh run reused published versions without manual version arguments. Annual bytes remained unchanged, so the changed-annual Projects path remains unexercised with real changed totals. The [operations guide](operations/crash-updates-and-recovery.md#resumable-crash-coordinator) records the detailed evidence and limits.

The November 23 online coordinator run acquired the full Provo Portal export, UDOT and City roads, completed the two new summary assignments and registered street/time 1.2.2 and road 1.4.0. The two added observations are outside Provo; all 1,363 mapped crash features and the annual CSVs remain unchanged. Complete consumer resources and the restricted concern export are staged for independent adoption. No interface or ownership changed. See the [refresh record](operations/crash-updates-and-recovery.md#november-23-2026-source-refresh) for source coverage and retained-observation limits.

The coordinator published this refresh and verified all 679 public files on staging and production, including complete downloads. Both existing consumer integration chats received verified pins and adoption instructions. Publication is complete; consumer deployment is tracked independently by the maintained live verifier and consumer workflows.

The November 27 online refresh uses the same coordinator and ownership boundaries. It registers street/time 1.2.3 and road 1.5.0, preserves all 1,363 Provo map features and annual active-transportation totals, and refreshes the complete consumer resources. Crash Trends gains 21 motorist crashes in its 2026 full-workbook input. The guarded concern preview covers 205 listings across 16 concerns. Existing reviewed prose was retained only after evidence comparison or review of the changed fields; two new outside-Provo observations received individual summaries. Summary readiness passed. The [refresh record](operations/crash-updates-and-recovery.md#november-27-2026-source-refresh) distinguishes registered packages from later publication and consumer verification. No new processing interface, scheduler or recovery destination is introduced.

The November 27 packages are now published, with all 705 catalog files verified on staging and production, including complete ZIP downloads. Both existing consumer chats received the verified handoff. PSW is instructed to adopt map, trends and concern resources together; each application's live result is verified independently of Hub publication.

Projects verified its unchanged annual release and downloads. PSW's guarded concern update is publicly verified for all 205 listings across 16 histories. Required CI recovered and PR #383 merged at `98bfa4a1`; a fresh state check made the approved runner reconnect unnecessary. Production deployment `dpl_6pVXjm8muPcnKLMSAK7bMv23JUkv` passed the coordinator's map/detail/concern checks and the separate rendered map/Trends check. The November 27 run is `live-verified`. No release or consumer interface changed during this operational recovery.


### Weekly crash refresh orchestration

An owner-requested local scheduled task runs each Monday at 09:00 America/Denver. It drives the existing resumable coordinator, including live Portal/UDOT/City acquisition, available police intake, summary review, shared derivations, immutable publication and public download verification. It compares actual consumer outputs and sends deduplicated update prompts to affected existing consumer tasks after verified publication. It does not apply consumer changes itself or equate a sent prompt with adoption. Unchanged annual data retains its pin without a Projects update prompt. The task uses the documented private browser environment and existing process-local credentials for read-only concern preview. This adds orchestration, not a hosted service or a new data transformation. The November 30 execution and its setup repairs are recorded in the crash operations guide and private run receipts.

The owner-requested December 2 full refresh follows the same coordinator and ownership boundaries. Source road revisions on two existing records passed individual summary review; the collection retains 1,926 groups, and all 1,363 mapped Provo features are unchanged. Street/time 1.2.5 and road 1.7.0 are prepared together with complete consumer companions. The full-workbook Trends input gains 13 motorist crashes in 2026, and the guarded concern plan advances provenance for 203 listings across 14 concerns without changing membership. Annual AT 1.1.3 remains unchanged. The [refresh record](operations/crash-updates-and-recovery.md#december-2-2026-full-refresh) separates registration, publication and verified consumer adoption. No new processing interface or recovery destination is introduced.

The December 2 packages are published through the standard catalog/ZIP pipeline, with all 757 public files verified on staging and production. Both existing consumer chats received the verified handoff. PSW PR #391 merged and deployed; the coordinator verified the live map, detail companions and all 14 updated concern histories, preserving 203 listings. Rendered Trends verification confirms the partial-year label and exclusion of 2026 from commuter comparisons. Projects independently verified its unchanged annual pin and downloads. The retained run is `live-verified`; publication and consumer adoption retain separate evidence.

## All-mode traffic warrant evidence (December 2026)

The [traffic warrant dataset](datasets/traffic-warrant-assessments.md) adds a separate all-mode Portal/UDOT reconciliation using the maintained conservative road matcher. Private source receipts and reviewed, dated evidence feed deterministic three-valued rule evaluation; a source registry and two distinct validation resources preserve agency findings separately from independent counts. The public allowlist contains minimized crash evidence, segment/intersection geometry, membership, burden and 32 static assessment shards. No hosted query service or recurring publication schedule is added.

`traffic_warrants` prepares, validates, explains and registers exact immutable packages. `publish_warrant_update` reuses catalog/ZIP publication, requires committed current main, verifies staged and live bytes/headers, then invokes the consumer exact-pin adopter. Streets Watch owns the admin-only `/traffic-warrants` interface, filtering and display, atomic manifest adoption and normal PR/deployment checks. Its server-side owner-session guard and admin-dashboard navigation restrict the map interface; the approved Hub dataset and consumer static release resources remain public. Previous AT dataset meanings and pins remain unchanged. Unknown phase, direction, local rule applicability and control history prevent full warrant assertions. The [validation report](research/traffic-warrant-model-validation.md) records seven independent count cases and the audit matrix discrepancy; full engineering decisions and treatment effectiveness remain unvalidated. The [operations guide](operations/traffic-warrants.md) covers expiry, recomputation, recovery, withdrawal and consumer rollback.

The warrant 1.0.1 correction explicitly gates four-hour signal curve results on typical-day evidence and retains that missing prerequisite in the public assessment. Existing 1.0.0 bytes are preserved; the consumer adopts the corrected exact pin.

### Traffic-warrant study-request screening

Version 1.1.0 adds producer-owned `screeningBranches`, `studyCandidates` and site-level study indexes. The producer reuses pinned crash windows and thresholds but does not gate study leads on engineering approval or full-warrant prerequisites. Numerical bounds separate assigned pattern records from uncertain context; qualitative movement/crossing/lighting hypotheses retain specific study questions. Severe harm can support general review independently of a numerical warrant. Full assessments, source-reported findings and immutable older releases remain unchanged. Streets Watch presents potential interventions and can compose a copyable study request; it sends no messages and remains owner-only. Definitions and confidence limits are in the dataset contract. Publication and exact-pin adoption use the existing checked catalog/ZIP workflow.

Version 1.1.1 corrects study-request confidence across every candidate family using assigned pattern recurrence, severe outcomes and comparison-count support. Missing engineering evidence remains separately in `questions`, never a confidence cap. Candidate evidence now names its pattern and assigned severe-crash count. The local three-crash recurrence guide is explicitly a screening convention, not an official warrant. Candidate membership, source pins, full assessments, history and admin-only consumer access are preserved; the compatible correction uses the existing immutable release and deployment workflow. See the dataset contract for the exact rubric and its validation limits.


The December 7 scheduled crash refresh exercises the existing changed-annual path: Portal annual AT 1.1.4 and the complete PSW map/Trends/concern bundle are prepared together, then published and handed to their independent consumers. Provisional 2026 annual membership advances to 87 while mapped Provo membership stays at 1,363. This is a source-data refresh, with no new interface or matching policy. The operations guide and retained coordinator receipt distinguish publication, consumer prompts and separately verified adoption.

The December 10 owner-requested refresh used the same coordinator, required summary review and complete-download pipeline. Annual AT 1.1.5 advances provisional 2026 membership to 90, and the deployed PSW map gains one crash for 1,364. Street/time 1.2.7 and road 1.9.0 accompany the complete map/Trends bundle. All 989 public files passed staging and production verification. Projects adopted annual 1.1.5, and PSW deployed the complete bundle and guarded concern update, preserving 203 listings across 14 histories. The coordinator records `live-verified`; rendered map, Trends and concern checks also passed. PSW's distinct map-linked Trends population has 91 records for provisional 2026, which remains excluded from population-rate comparisons. No population definition, matching rule or processing interface changed. The [refresh record](operations/crash-updates-and-recovery.md#december-10-2026-full-refresh) records source review, publication and verified consumer adoption.


## Independent development hosts

The December 7 GEEKOM setup adds a second development checkout and a verified,
independent private workspace. It reuses existing historical-path restoration,
changes only the host's mutable active pointer, and leaves immutable packages,
publication ownership and Mac schedules unchanged. Host-specific paths live in
ignored configuration. See the [private workspace guide](operations/private-workspace.md)
for snapshot provenance, dependency setup and handoff behavior.

## Preliminary traffic study instructions

The [neighborhood playbook](research/mock-traffic-study/README.md) provides an agent-facing procedure with criterion admission, verified source routes, prepared historical diagrams/narratives, study-scope mappings and a report template. `scripts.mock_study_evidence` verifies pinned resource hashes and retrieves site geometry plus deduplicated 12/36/60-month recorded-pattern evidence. It adds no classifier, publication, schedule, network dependency or change to released bytes. PSW remains owner of reports; runtime analysis reads only relevant public narratives and never media. Historical control/geometry evidence stays dated. PSW owns the guide, dated review schema and crash map presentation. Relevant tests with missing data remain open questions. The Hub retains evidence, helpers, tests and private ledgers. [Validation](research/mock-traffic-study/README.md) distinguishes independent source replay, prepared-input reasoning and fresh-agent runs; no engineering-outcome accuracy is claimed.

The PSW playbook also performs a dated school-context screen through `scripts.mock_study_context`: hashed Safe Routes 1.3.1 routes, plan points, school identities and matched bicycle annotations are selected within a documented 25 m discovery tolerance in UTM 12N. This is a read-only exploratory selection, not a new released spatial join, hazard measure or warrant. Future-snapshot and planned-campus inputs are excluded; archived approval and modeled-context provenance remain explicit. The coverage audit supplies fixed scope mappings and a PSW-text maintenance pathway. No new acquisition, consumer adoption or release is introduced.

## Activity index missing-source extension (December 10, 2026)

Activity method/release major 2 preserves native rows, the 2024 reference and fixed geographic
panel while adding `pipelines.activity.missing`. It first uses current partial-month
stratified means with at least 35% coverage per native stratum and a fully supported baseline.
Where a source is wholly missing, seasonal and peer-scaled candidates undergo separated
selection, calibration and evaluation with disjoint outage blocks. Observed zeros remain
observed; excluded source values never become healthy observations. Configuration/membership
breaks cannot be filled away. No observed panel weight is silently reassigned.

The owner requested reasonable trend lines rather than perfect data. Partial estimates
therefore carry a descriptive historical-error envelope and original performance warnings;
whole-source estimates retain independent validation gates. The envelope, panel sensitivity,
observed/estimated shares and per-site contributions are separate export fields. Native
series and old candidate bytes remain unchanged. Four manifest-listed resources retain
contributions, model selection, validation and masked known-data cases. The normal update,
private receipts/backup, exact release approval, catalog-generated ZIP and withdrawal workflow
are unchanged; no schedule, runtime service, acquisition or consumer changes are added.
The [audit](research/activity-source-audit.md#missing-source-validation--method-200) records
measured errors and the limited one-month whole-source support. Deployment and source reuse
remain separate approval steps. Provo Streets Watch will separately assess visualization,
crash/activity comparisons and incompatible date coverage at the owner's request.

### FARS integration

The crash coordinator checks NHTSA's annual national and auxiliary FARS CSV
archives starting in 2010. The Hub retains content-addressed archives and a
checksummed receipt. A candidate enters the same locked collection update as
Portal, UDOT and police inputs. Existing observations and reviewed links define
the initial groups. FARS observations with coordinates inside the pinned Provo
city boundary can attach to those groups or enter as reviewed additions.
Out-of-city and unlocated observations stay in the source audit. The review report preserves both the candidate evidence
and unresolved matches. Activation of automatic matching requires a validation
record. The intake keeps the last accepted FARS evidence if a revised source
weakens its linkage.

The FARS outcome and label adapters feed the Hub's summaries and versioned
annual package. Release 2.0.0 uses the integrated Provo crash population and
includes the accepted public FARS facts and labeled source tables. The
Streets Watch projects all retained public FARS tables and rows into the existing
crash detail, showing official field titles, source columns, readable values and
original codes. Compact fields remain for established consumer calculations;
complete source-table fields use the same supporting-detail and duplicate-display
rules as other sources, including FARS wording for unknown/not-applicable values
and decoded base/NAME companions. Source codes remain visible in expanded details.
The complete archived fields remain independently indexed for filtering; this
presentation-only change does not change released values or pins. Publication and consumer adoption still
require the summary-readiness gate and exact release pins. See the
[FARS operations notes](operations/crash-updates-and-recovery.md#fars-source-intake).

## Private motorist-only companion (December 13, 2026)

The [private motorist contract](datasets/motorist-only-crashes.md) implements the population and adapter tests from the [PSW plan](research/motorist-crash-export.md). Accepted Provo receipts, UDOT and the entire AT identity set feed separate, checksummed year files under the configured private crash root. The Hub owns admission, historical factor provenance, conflict holds, occupant outcomes and City road assignments. The verified annual comparison and private map eligibility use different denominators. PSW owns future presentation.

The [normal updater and recovery workflow](operations/crash-updates-and-recovery.md#private-motorist-only-companion) checks the companion after AT summary readiness and road preparation and on rollback. The coordinator checks the pair again on resume. The dependency hash binds source, definition, geometry and producer changes. The intake lock protects pointer replacement after validation. A failure after intake is reported as partial. Only the private motorist pointer is written by the companion. The existing Monday schedule and consumer publication steps remain unchanged. No new hosting, disclosure or consumer dependency enters the routine producer.

The separate compatibility harness uses an installed PSW checkout and its Node tooling in an isolated private output. It passed the 17-year data checks. The existing PSW allowlist excludes Motorist and the standard importer requires reviewed prose. The checkbox, full public release workflow and motorist-specific FARS intake remain proposals.

### Location-specific review inputs (December 13, 2026)

The on-demand `scripts.mock_study_evidence review` command joins the pinned all-mode site, membership and evidence files to dated Safe Routes context and the relevant assessment shards. It verifies resource hashes and records both manifest digests plus a separate working definition digest. Earlier windows omit later per-site missing fields. The extractor retains independent membership and uncertainty per component alongside the unique union. The review command does not classify unobserved crossings or assign public map identities.

The [review method](datasets/traffic-warrant-assessments.md#review-method-110-separate-from-release-numbers) corrects control, coverage and alternative checks for future assessments. The PSW procedure owns the register, brief, dated review and event ledger. Keep packets in ignored private review folders. Recreate from matching source and method pins on failure. No new schedule, release, automatic reassessment, deployment or consumer adoption occurs.

## Neighborhood study history

The Hub owns [City study evidence](datasets/neighborhood-traffic-studies.md). A weekly device check and on-demand scanner compare five district indexes with private source hashes. [Manual review and versioned staging](operations/neighborhood-traffic-studies.md) separate discovery from public release. PSW consumes a separately approved immutable pin and owns all private resident communications. The initial archive is under review. Direct discovery returned HTTP 403 during development, so incomplete checks require follow-up.

The Monday review includes district minutes, archived minutes and presentations. The scanner creates private page leads with Poppler and optional candidate street matches. Manual archive searches cover older records and blocked downloads. Missing district minutes block a baseline advance. Unreadable pages require review. Public request evidence is optional, cited and distinct from implementation outcomes. No queue, resident identity or raw minutes enter a release. Existing pins, approval, rollback and hosting stay unchanged. Fixture tests cover archive discovery, extraction gaps and citation validation. The December 13 live check returned HTTP 403, so archive completeness remains unverified.

On-demand traffic studies now compare latest, completed calendar and daily rolling crash windows over five years. The evaluator groups consecutive endpoints by event membership and preserves uncertainty and the current cutoff verdict. The private [replay procedure](operations/traffic-warrants.md#historical-window-checks) joins candidate study identifiers to pinned all-mode evidence and scores a numerical screen only. No new services, dependencies, scheduled runs or release changes. The public package opts out of extra detail. Tests compare compressed runs with every daily endpoint including leap dates, exercise missing coverage and verify that historical hits cannot promote current status.

### December 14 weekly crash release

The existing online coordinator refreshed Portal, UDOT, City roads and FARS, completed five evidence-reviewed summaries and verified the paired private motorist release. Annual AT 2.0.2 adds one December 9 cyclist crash to provisional 2026, totaling 94; prior years are unchanged. The prepared map adds the same crash, reaching 1,365 points, with street/time 1.2.11 and road locations 1.12.0. Source corrections, case-watch comparison and separate publication/adoption evidence follow the [crash recovery guide](operations/crash-updates-and-recovery.md#december-14-2026-weekly-refresh). Data ownership and disclosure boundaries are unchanged.

### December 17 crash refresh

The existing coordinator prepared annual AT 2.0.3, street and occurrence time 1.2.12 and road locations 1.13.0. The map and annual series each gain one Provo bicyclist crash. The paired motorist collection passed verification with no overlapping state IDs. Ownership, geographic filters and publication boundaries are unchanged. See the [refresh record](operations/crash-updates-and-recovery.md#december-17-2026-refresh).

Production verification passed for the complete catalog, Projects 2.0.3, PSW map and Trends, and all 16 concern histories. The PSW importer preserved the two separately reviewed motorist entries. The public motorist layer retains its existing 24,940 features.

### December 20 crash refresh

The [December 20 refresh](operations/crash-updates-and-recovery.md#december-20-2026-refresh) prepares annual AT 2.0.4, street membership and occurrence time 1.2.13, and road locations 1.14.0. Streets Watch now uses its own adoption script to verify the paired private motorist release against the staged active transportation map. It builds the public motorist layer, index and details with the same Portal receipt as Trends. Check the motorist manifest hash and mapped count against the coordinator before adoption and verify both layers after deployment. Private motorist inputs stay out of the public Hub catalog and concern export.

The December 20 releases are live. Projects serves annual AT 2.0.4. Streets Watch serves 1,367 active transportation crashes by default and 24,979 additional motorist-only crashes on request. Both layers, the combined index, Trends and all 16 concern histories passed production checks.

### December 21 weekly crash refresh

The [December 21 refresh](operations/crash-updates-and-recovery.md#december-21-2026-weekly-refresh) prepares annual AT 2.0.5, street membership and occurrence time 1.2.14 and road locations 1.15.0. One UDOT pedestrian crash adds a Provo map point and increases the integrated annual count while Portal-only Trends stays unchanged. Both map layers share the accepted workbook. The motorist source remains private. Consumer deployment requires independent verification.

## December 23, 2026 crash refresh

The managed update checked UDOT, the Provo road network and FARS online, then incorporated the December 22 Portal export and reviewed the changed summary. The coordinator reused those verified inputs offline. Annual AT 2.0.5 is unchanged. Street membership and occurrence time 1.2.15 and road locations 1.16.0 accompany the revised map snapshot. See the [refresh record](operations/crash-updates-and-recovery.md#december-23-2026-refresh).

The same all-mode Provo workbook, UDOT capture and roads feed a separate warrant assessment 1.1.2. Its publisher assembles the shared catalog once after registration of the map and city packages, verifies staged and promoted resources and starts warrant adoption. Streets Watch applies the sealed map and concern changes separately. The city reassigned all segment IDs, with 4,484 exact one-to-one physical geometry matches. Streets Watch redirects older warrant segment links by that correspondence. The county CollisionCam workbook and aggregate ranking process remain separate in Streets Watch.

## December 27, 2026 crash refresh

The [December 27 refresh](operations/crash-updates-and-recovery.md#december-27-2026-refresh) retains annual AT 2.0.5 and prepares street membership and occurrence time 1.2.16 and road locations 1.17.0. The paired Streets Watch preview uses the December 25 Portal cutoff. The same workbook, road capture and UDOT inputs feed warrant release 1.1.3. All 4,484 city segment IDs changed again. Matching unique physical geometry IDs across retained releases gives 8,968 legacy links to redirect. The separate county workbook feeds CollisionCam. Publication and consumer adoption require live verification.

The December 27 releases are live. Verification covered the complete Hub catalog, the 14 Projects city downloads and the Streets Watch map layers, warrant files and 16 concern histories. Only release references changed in concern histories.

## December 28 intersection comparison

The road release review now compares the canonical JSON of matched intersection features. This prevents a difference between in-memory and stored coordinate types from flagging identical points. Geometry, matching rules, public fields and the private source boundary stay the same. See the [road package contract](datasets/crash-road-segments.md).

## January 1, 2027 crash refresh

The [January refresh](operations/crash-updates-and-recovery.md#january-1-2027-crash-refresh) prepares annual AT 2.0.6, street membership and occurrence time 1.2.18, and road locations 1.19.0. The paired map includes 1,370 active transportation crashes and 25,008 optional motorist-only crashes. The map can include UDOT observations before the Portal supplies the individual records used in Trends. Consumer deployment remains separate.
