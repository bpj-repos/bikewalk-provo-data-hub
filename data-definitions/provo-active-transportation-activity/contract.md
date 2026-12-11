# Provo active transportation activity

Dataset ID `provo-active-transportation-activity`; initial candidate, not an approved release.
The Hub owns normalization, deduplication, exclusions, coverage and index calculations.
Source stewards own their records. Consumers independently adopt exact approved pins.

## What this measures

Activity means events recorded at specified counting lines or signal devices, not unique
people, complete journeys, miles or all travel in Provo. Walking/cycling/rolling remain
combined where the provider labels mode `undefined`. Bicycle-only counters remain bicycle
measurements. Never sum this dataset's different units, overlapping summaries, directional
channels, dependent estimates or raw/model pairs into a city total.

The initial experimental monitoring index uses two fixed physical locations: Provo River
Trail at 1300 W (mode undefined) and University Avenue northbound (bicycle). Each has weight
0.5. The southbound device is excluded from the headline panel for the whole series because
its July 2025 onward discontinuity is unresolved. Its observed data remains available,
with disputed periods marked excluded. The two directions are one geographic corridor.
MAG summaries matched to those devices are dependent validation, never extra panel sites.
College Connector at Carterville and Orem SR-52 are outside the pinned Provo polygon and
remain labeled regional annual references. No daily values are fabricated from annual data.
Signal samples are separate street-crossing measurements; they lack a comparable baseline.

## Index and plus/minus

The index begins in January 2023; 2024 is the fixed baseline (100). Audit found every native
bucket in all 12 baseline months at both panel sites. For each location/month, calculate
means separately by weekday/weekend and native AM/PM/Other bucket. Standardize the target
means to baseline counts of weekdays/weekends, sum, and divide by the similarly constructed
baseline sum. Require 90% of expected days in every stratum, at least four baseline days,
and at least 100 expected baseline passages in the month. Missing or tiny baseline support
withholds that location and the combined index; weights are never silently reassigned.
No seasonal trend is inferred from comparing unlike calendar months.

The central value equally weights the two physical locations. `plus_minus` is a symmetric
method-sensitivity envelope covering leave-one-location-out and 80/90/100% coverage
alternatives where computable. The endpoint weights also bound trail weights 0.25, 0.50 and
0.75. `lower`/`upper` are central minus/plus that radius. This is **not a statistical
confidence interval**, a bound on citywide error, or a correction for shared sensor bias.
One-site components cannot estimate spatial sensitivity and have blank plus/minus values.
The separate sensitivity table compares 2023 and 2024 baselines, clearly labeled as different
reference levels; those incompatible origins are not pooled into the headline interval.
Large sensitivity is reported, not hidden. There is no independent matched field calibration.
Unresolved trail relocation and configuration continuity remain explicit limitations accepted
for experimental monitoring, not evidence of representative citywide validity.

## Native identity, time and missingness

Site IDs are source-qualified. Configuration rows carry provider start/end evidence; unknown
intervals are blank. Unknown historical configuration is not a claim that the current point
applies throughout history. Physical-site groups prevent double-counting providers/directions.
A native observation identity binds source, site, date, grain, bucket and metric. Exact
duplicates collapse with all source IDs/hashes retained; conflicting duplicates fail review.
Corrections across complete receipts retain prior immutable bytes and produce revision rows.
Absent observations are retained with a review flag, never deleted by a refresh.

Calendar dates use the provisional America/Denver interpretation in `method.json`. Named
counter buckets have no verified clock boundaries: UTC times stay blank. Signal offset-free
instants use America/Denver; ambiguous/nonexistent DST instants fail. Explicit offsets are
respected. Local daily intervals span 23, 24 or 25 hours. Annual rows have YYYY dates and no
invented daily intervals. Report windows are end-exclusive. Daily weekday/weekend calculations
use the local date. Provisional partial months are not annualized.

A numeric zero is an observed zero. Blank is unavailable, not zero. Negative counts are
retained but excluded; partial days expose observed sums and blank complete totals. Missing
buckets/days and absent months affect coverage. Daily completeness means all published native
slots exist, not that a sensor ran continuously. PEDAT daily reporting completeness is
unverified; a zero summary with empty rawData produces unavailable, never zero.

Raw button presses, requested cycles, buffered detections and PEDAT modeled crossings are
separate metrics/units. The provisional controller comparison metric is requested cycles,
which reduces repeated-button-press inflation but remains dependent on recall/cycle timing.
No conversion to people is made. PEDAT overlaps those inputs and cannot be summed with them.
Overlapping PEDAT query windows can return different values: the longest query in a receipt
is the primary daily series; shorter query variants remain separate diagnostic observations.
They never enter a daily sum twice. No local correction or reconstruction is currently made.

## Quality and exclusions

Reject incomplete ID inventories, duplicated paging IDs, unknown schemas/modes/buckets,
conflicting native values, changed retained hashes and unexpected geometry. Preserve negative
counts with exclusion reasons. Flag spikes against same-month native-series medians and
seven-day identical runs (including zeros). Those flags alone do not suppress real events.
The documented southbound July 2025 discontinuity is an explicit suspected-malfunction
exclusion. Any further manual exclusion must be a versioned method input with affected
identity/window, evidence and reason; no silent removal or statistical winsorizing.
Provider duplicates are removed before statistics. Configuration changes, maintenance gaps,
recall/cycle changes and relocations require evidence; missing metadata stays unknown.

## Resources, rights and versions

The manifest lists all CSV observations, sites, periods, coverage, revisions, indices,
sensitivity and validation, plus JSON method, source register, provenance, dictionary and
change notes, boundary and this guide. Standard `scripts.build_catalog` machinery generates
the complete ZIP. Private raw receipts are excluded. Full independent reconstruction needs
those source receipts unless redistribution is approved; public computed formulas and field
meanings remain inspectable. No blanket MIT/CC0 license applies to provider data.

The initial source reuse permissions are unverified. An approval file must bind the exact
manifest, reviewer/date and each source-specific reuse evidence before registration. Approval
may establish rights beyond the acquisition-time registry; retain the decision with the
release record rather than changing immutable candidate bytes. The existing release ledger,
withdrawal rules and deployment checks apply. No consumer adoption is included.

Corrections under the same meanings use a patch; compatible new measurements use a minor;
changes to panel/baseline/units/identity/index meaning require a major version. New sensors
never silently alter weights. Unchanged semantic data/configuration/producer reuses the
previous candidate. Private retrieval timestamps are excluded from deterministic outputs.
