# Activity dataset maintenance

See the [contract](../../data-definitions/provo-active-transportation-activity/contract.md),
[source registry](../../data-definitions/provo-active-transportation-activity/sources.json),
[implementation plan](activity-implementation-plan.md) and [source audit](../research/activity-source-audit.md).
Commands run from the Hub root with its existing `.venv` GIS environment. No new service,
API key, recurring automation or consumer dependency is introduced.

## Bootstrap and normal update

Set `BWP_SOURCE_REPO` to the canonical BikeWalk checkout on this host. Never encode a Mac
path in production code. The retained research snapshot is resolved relative to this root.
On GEEKOM use the sibling checkout and `.venv/bin/python`.

```sh
.venv/bin/python -m scripts.activity import-snapshot private/activity/intake/YYYY-MM-DD-retained
.venv/bin/python -m scripts.activity update --offline \
  --receipt private/activity/intake/YYYY-MM-DD-retained/receipt.json
.venv/bin/python -m scripts.activity update
.venv/bin/python -m scripts.activity status
```

The normal update captures all five registered sources, replays ordered prior receipts,
normalizes and prepares a private immutable candidate and complete catalog-generated ZIP.
It does not register/publish. The default workspace is `private/activity`; `--workspace`
selects another host-specific private root. The default online counter query is full history.
Signal estimates use bounded monthly windows from January 2026; raw controller samples use
7–9 a.m. on the day before exclusive `--until`, at the three explicitly registered pilot
signals. These do not establish the availability of all Provo-area signals.

For a deliberate historical overlap, use `--since YYYY-MM-DD --until YYYY-MM-DD`.
Counter acquisition starts at the beginning of the selected month (native calendar fields).
Signals use the exact requested start/end. Earlier observations remain; they are not deleted
or incorrectly marked absent outside the query window. Select one or more `--source`
options for source-specific refresh. A cadence of monthly review, quarterly MAG refresh and
annual full-history review is a proposal only; no scheduler was installed.

To resume an interruption, repeat the same command with `--run private/activity/intake/RUN`.
Requests already completed in that run reuse verified raw bytes. Changed requests fail
closed; choose a new run for changed windows/configuration. Each ArcGIS page is checked
against its requested object IDs and complete before/after inventories. Duplicate native
records in different provider IDs are deduplicated later, without summing. Requests have
45-second timeouts, three bounded attempts and modest inter-request delay. A failed source
prevents activation of a new candidate, preserving the prior candidate and public releases.
Completed partial checkpoints remain private for resume; they are never published.

## Replay, validation and versioning

```sh
.venv/bin/python -m scripts.activity update --offline
.venv/bin/python -m scripts.activity prepare private/activity/rebuild/1.0.0 \
  --receipt private/activity/intake/OLDER/receipt.json \
  --receipt private/activity/intake/NEWER/receipt.json --version 1.0.0
.venv/bin/python -m scripts.activity validate PACKAGE MANIFEST_SHA256
```

Replay receipts in acquisition order. Every source receipt and response hash is verified.
Frozen raw bytes, method/configuration, dictionary/contract and producer determine output;
wall-clock timestamps are confined to receipts/status. Two fresh output directories must
produce identical package and ZIP bytes. `--previous PACKAGE` returns unchanged for the same
semantic observations/configuration/producer. Update automatically reuses the prior candidate.
A failed check cannot modify it. A nonblocking filesystem lock serializes updates; concurrent
attempts fail instead of racing. Direct preparation also refuses different bytes at an existing
output path. Published versions remain protected by the approved manifest ledger.

The status file separates last build time, last online successful refresh, per-source
acquisition timestamps, actual-through dates, failure and last good candidate. Actual-through
is a maximum date, not proof of continuous coverage; use `coverage.csv` and daily/monthly
coverage. `status` reports series older than the configured 60-day review threshold. An
unchanged provider response never creates a new release version. Patch/minor/major semantics
are defined in the contract; baseline/panel changes require a major version.

Review `observations.csv` flags and `revisions.csv`, including historical PEDAT differences.
The source register and method are versioned. Explicit sensor exclusions need evidence,
reason and date window in `method.json.exclusions`; no blanket suppression of spikes or
stored zeros. The current known southbound malfunction is recorded in its counter-site rule.
Check provenance and fixed panel membership whenever locations/configuration change.

## Release gate and standard publication

Prepare the complete candidate first. Retain a private owner approval JSON containing
`dataset`, `manifestSha256`, `reviewer`, `date`, and `sourceReuse` keyed by every used source,
with `approved: true` and an `evidence` pointer for each. Public availability or the UDOT
informational disclaimer alone is not verified redistribution permission. The initial
candidate awaits that source-specific decision and exact-manifest approval.

```sh
.venv/bin/python -m scripts.activity register PACKAGE MANIFEST_SHA256 --approval PRIVATE_APPROVAL.json
.venv/bin/python -m scripts.build_catalog "$BWP_SOURCE_REPO" build/NEW-STAGING
.venv/bin/python -m scripts.verify_public_catalog build/NEW-STAGING/public --stage STAGING_URL
# After promoting that exact verified deployment:
.venv/bin/python -m scripts.verify_public_catalog build/NEW-STAGING/public
```

Registration copies only manifest-listed files and appends the immutable pin under a lock.
The approval must be an actual owner decision; do not generate affirmative approvals from
assumptions. A private catalog rehearsal may inject a candidate ledger in an isolated local
builder root; that is not registration or publication. `verify_public_catalog --local
http://127.0.0.1:PORT` supports a local rehearsal with proper MIME/CORS/attachment headers.
Every resource and ZIP must match exact bytes. Use the [maintainer guide](maintainer-guide.md)
for usage checks, staging, stable promotion and withdrawal; keep prior approved pins intact.
No consumer integration or automatic adoption belongs to this command.

## Backup and recovery

Git includes code/definitions/docs, not raw input receipts, status, candidates or approvals.
Back up the entire `private/activity/intake` tree, audit receipts, status and final candidate,
plus any exact release approval. The source receipt paths are relative and portable; the
mutable status pointer uses local absolute paths. Restore raw bytes into an empty private
root, verify all response/receipt hashes, then replay explicit restored `--receipt` paths in
a fresh workspace. Do not reuse a status pointer from another host without remapping paths.
Keep the pinned boundary and full BikeWalk Git history available for standard catalog builds.
Never overwrite or delete the source research snapshot. Use the repository's approved
private backup destination for off-machine copies; a local archive alone does not protect
against loss of this computer. No off-machine transfer is implied by this implementation.

After failure, inspect `status.json.error` and the named run checkpoints. Resume identical
requests or create a new run. Roll back by selecting the retained previous candidate;
published rollback must first honor the current withdrawal ledger. Restricted raw sources
and review decisions never go into a public staging tree or Git.

## December 10 implementation verification

The completed private candidate contains 28,333 native/diagnostic observations, 267 site
configuration/reference rows and 232 retained observation revisions. Forty monthly combined
index values cover January 2023 through April 2026. The later counter-supported series is
unavailable rather than extrapolated. Raw source data remains primary.

Verification passed all 81 Hub and 260 crash tests with the canonical source configured.
Two offline builds from frozen receipts produced identical manifest, all 16 package files and
complete ZIP. Repeat preparation returned unchanged. A completed live-signal run resumed
from its existing verified checkpoints. A local full catalog rehearsal verified all 1,006
files, including bytes, hashes, MIME, CORS and ZIP attachment headers; all 989 prior files and
old catalog dataset entries remained equal. The existing stable public deployment also
passed all 989-file checks. No candidate was deployed to staging or stable because source
reuse/exact-release approval remains pending.

Private evidence lives under `private/activity/`; the status file identifies the current
candidate. Catalog/rebuild records live under `private/activity/verification/MANIFEST_PREFIX/`.
A verified private backup under `private/backups/activity/2026-12-10-MANIFEST_PREFIX/`
retains raw receipts, audit metadata, status and the candidate. Replaying the restored receipts
from a fresh path reproduced the same candidate. This was a local restoration test, not an
off-machine backup or another-host execution. No field calibration or relocation history
was verified. The source audit and method explicitly retain these empirical limitations.

Exact candidate for release review: version `1.0.0`, manifest SHA256
`29ad489c56f4786c3724db1f89b26271ae5990b194066952784dbb6c833374df`; complete ZIP SHA256
`1326f68b0780a34979f879551af7ab849be6fcd07a178991e38b14f13fa1eb61`. No release decision has been recorded.

## Missing-source method 2.0.0

The default prepare/update release version now follows `method.json.methodVersion` (2.0.0).
The candidate's index meaning has changed, so do not overwrite or re-register the earlier
1.0.0 package. An explicit version must match the method's major version. Rebuild with:

```sh
.venv/bin/python -m scripts.activity update --offline --version 2.0.0
```

The update retains current receipts and rebuilds the new manifest, complete ZIP and four
additional resources: contribution rows, model/selection evidence, validation summary and
held-out case rows. Existing approval/publication rules are unchanged. The old 1.0.0 exact
pin above records the historical candidate; it is not approval of 2.0.0.

Partial-period observations take precedence over a wholly missing-source prediction. The
method separates 2023 model selection, January–June 2025 calibration and July 2025–April
2026 evaluation; it rejects overlapping windows and baseline-year validation leakage.
Estimates start May 2026. Review the exact `availability`, `estimated_weight`,
`prediction_interval_kind` and `quality_warnings` fields; the historical-error envelope
is a descriptive trend aid, not a nominal-confidence guarantee. All native records remain
unchanged. An entirely absent panel or a detected configuration change remains unavailable.
Changing these rules is a new method/version decision, not an automatic relaxation on failure.

Verified 2.0.0 candidate: manifest `7803a6180ca867438b5a0e50691898f561dbcaa0cfb327a8ad52c3ab70f1b9c8`, ZIP `055f748431a67c52b67656588df154bb3186d793c501b499fd7ce67a97da72bc`.
All 89 Hub and 260 crash tests passed. The complete 20-file package and ZIP reproduced
byte for byte, unchanged preparation reused the candidate, and fresh-path backup restoration
reproduced it. The local catalog verifier checked all 1,010 files and headers; all 989 prior
files/pins remained unchanged. Native observations/sites/periods/coverage/revisions and every
previously available index value/range equal the retained 1.0.0 candidate. Only May's bicycle
component and combined index gain estimated values. No public candidate deployment occurred.
Evidence: `private/activity/verification/7803a6180ca8/`; verified local backup:
`private/backups/activity/2026-12-10-7803a6180ca8/`. Verification server stopped; no temporary
worktree or browser tab was created. Source reuse/exact release approval remains pending.
