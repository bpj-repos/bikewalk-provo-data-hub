# Active transportation activity implementation plan

Owner-requested December 10, 2026. Dataset: `provo-active-transportation-activity`.
Status: implementation in progress; no release approved or published.

## Scope and acceptance

Deliver maintained, manually runnable acquisition, frozen-receipt replay, quality-controlled
measurements and a private initial release candidate. Retain walking, cycling and rolling
source labels and units. A relative index is gated by evidence; no exact citywide trips,
people or miles, dashboards, crash ratios, consumer changes, agency messages or schedule.
Do not infer redistribution rights from public access. Exact manifest/reuse approval
precedes registration and publication. Preserve every existing release pin.

## Execution sequence

1. Audit retained November 8 captures and current providers: history, revisions, units,
   geometry against a pinned municipal boundary, source overlap and reuse terms.
   Record endpoints, requests, cadence, permission evidence and geographic limits.
2. Define identities/configuration epochs, native grains, missingness, quality flags,
   provisional status and index readiness rules before selecting a baseline.
3. Implement bounded/resumable source refresh and historical overlap/full refresh,
   immutable private receipts, revisions, concurrency locks and last-good status.
   One normal updater orchestrates acquisition, replay and candidate preparation.
4. Normalize source-specific observations without zero filling. Preserve annual-only
   records, raw presses, request cycles and modeled crossings separately. Match duplicate
   physical sensors. Export daily/monthly summaries only where native evidence supports them.
5. Implement fixed-panel baseline/coverage gates and sensitivity outputs. Assess
   compatible manual validation and dependent provider comparisons. Withhold unsupported
   index values with reasons; draft future simultaneous field-count protocol.
6. Package all reusable resources in one manifest; use existing catalog ZIP machinery.
   Exercise deterministic replay, unchanged reruns, interruption/correction/failure,
   DST, missing/zero, configuration changes, duplicate feeds and immutable versions.
   Run both repository test groups and preserve old catalog bytes.
7. Update design, contracts, source registry, usage/operations/folder guides. Commit and
   push verified code. Present the complete exact candidate and remaining release decision.
   Only following required approval, register and verify staging/stable publication.

## Initial audit constraints

The retained capture reports three Provo-labeled UDOT counters but only two physical
settings: one trail counting line and two directions of one bicycle corridor.
The trail relocation history and southbound July 2025 onward discontinuity require
explicit review. Provider-area signal membership is not municipal membership.
PEDAT estimates and their button inputs are dependent measurements. Empty model
responses remain unavailable even when a response summary says zero.

## Evidence and completion log

- Read repository ownership/design/operations and source snapshot README. Clean main
  at `4271907`; fetched upstream and created `codex/active-transportation-activity` in
  the retained primary checkout. No temporary worktree created.
- Current source audit, implementation, candidate and verification results will be
  recorded here as completed, with empirical and publication limits kept separate.

## Implemented and verified

- Source registry, pinned geographic membership, native measurement/epoch contract and
  reproducible acquisition/replay are implemented. December captures found 23,039 exact
  duplicate UDOT records and no counter history newer than May. Regional sites remain outside
  Provo membership. Source-specific redistribution permission remains unverified.
- Owner steering accepted imperfect data with ± sensitivity and removal of likely
  malfunctions. The experimental 2024-based two-location panel and explicit southbound
  exclusion implement that request; citywide validity remains unclaimed. No modeled
  replacement, weather correction or unsupported historical backcast was introduced.
- Native/period/index/coverage/revision/sensitivity/validation resources, dictionary,
  method/provenance and complete ZIP are implemented. Source failure preserves last-good
  state; source-config changes gate index interpretation. See the source audit for actual
  coverage, dependent validation and the unmatched manual-count evidence.
- Focused tests exercise missing versus zero, DST, duplicates/conflicts, malfunction and
  configuration exclusions, fixed panels, sensitivity, corrected/absent records, checkpoint
  reuse, receipt corruption, deterministic outputs, failure preservation and exact approval.
  Both repository groups passed with the retained source configured (81 Hub, 260 crash).
- Independent frozen rebuild and ZIP comparison, unchanged rerun, successful checkpoint
  resume, local catalog byte/header verification and a fresh-path backup restoration passed.
  Existing 989 public files also matched the deployed approved catalog. Final candidate
  manifest and verification/backup locations are recorded in the operations guide.
- No release-ledger change, public candidate deployment, consumer modification, agency
  contact, fieldwork or recurring schedule occurred. Exact package/reuse approval is the
  remaining publication gate. No temporary worktree or browser tab was created; temporary
  local verification servers were stopped.

## Owner-authorized missing-source extension

The owner requested missing periods not mechanically depress activity, then clarified that
reasonable trend lines matter more than perfect data. Implement method 2.0.0 with unchanged
panel/baseline, separate observed/estimated contributions, explicit partial-period estimates,
and a comparison of seasonal versus peer-supported whole-source estimates. Keep chronological
selection/calibration/evaluation separate, retain actual held-out results, and expose wider
historical-error envelopes and warnings where a confidence claim is unsupported. Preserve
credible zeros, malfunction exclusions, old candidate bytes and source reuse/release gates.

After verification and commit/push, create the explicitly requested Provo Streets Watch
planning task: how to show activity alongside crashes, compare their association, communicate
relative crash-to-activity trends and handle date-filter/coverage mismatch. Consider static
summaries next to existing last-month/year counts. This is a planning handoff, not authority
to implement a consumer, publish the candidate or claim a population exposure rate.

The extension is implemented and verified: 89 Hub/260 crash tests, native-data parity,
unchanged prior observed indices, deterministic complete ZIP, local catalog verification and
backup restore passed. May now has a partial-period estimate; later complete outages remain
unavailable. The separate PSW planning handoff follows code commit/push.
