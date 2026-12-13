# Provo traffic warrant assessments

`provo-traffic-warrant-assessments` is an all-mode evidence-screening dataset for intersections and road segments. It includes motorist-only crashes. It is separate from the managed active-transportation crash dataset and does not change that dataset's membership or pins. The Hub owns reconciliation, geography, rules, evidence membership and assessments; Streets Watch owns presentation and exact-pin adoption.

The initial comparison profile contains 38 rule entries: current and historical all-way stop, minor-road stop, yield, all nine signal warrants, marked-crosswalk scoring and enhancement, school crossing/speed/guard, no-turn-on-red, protected-left and supplemental treatment considerations. The registry records source URL, edition, section, provision, inputs and report contributions. Historical letters are not substituted for current letters. Supplemental treatments are not represented as numerical crash warrants. The complete definitions and presentation inventory are in [the warrant research](../research/provo-traffic-warrants.md), [field feasibility](../research/traffic-warrant-data-feasibility.md) and [intervention crosswalk](../research/crash-evidence-intervention-crosswalk.md).

## Meaning and confidence

Each assessment retains `componentStatus`, `status`, missing inputs, threshold branches, lower/upper counts, evidence IDs, margins and window boundaries. States are `met`, `not_met`, `unknown` and `not_applicable`. A component meeting a threshold is separate from a full warrant. Neither is an installation order. Local rule applicability, dated controls, geometry applicability and engineering review gate full positive results. Current Federal 11th-edition Revision 1 is a comparison profile; local adoption has not been established.

`confirmed` includes only explicitly reviewed treatment-eligible crashes with certain membership and no unresolved source conflict. `possible` is an upper bound **within recovered records**, not a bound on unreported or missing crashes. A negative requires affirmative complete site coverage. A preliminary angle/pedestrian or turn pattern is a search aid, never crash correctability. A crash's milepoint direction does not establish vehicle heading. Generic right turns cannot establish right-turn-on-red; generic left turns cannot establish permissive signal phase.

Confidence labels describe evidence support, not statistical probabilities. For exact crash counts, confidence depends on source completeness, spatial sensitivity, dates and reconciliation. For full crash-based warrants, movement/control/eligibility review remains necessary. Volume, gaps, pedestrian demand, sight distance and alternatives-trial requirements cannot be supplied by crash records alone. Curve-based signal warrants accept a dated source-backed worksheet result; their curves are not digitized in this release. School and crosswalk scoring functions accept measured inputs. Decimal gaps in printed school bands and the overlapping 12,000-ADT crosswalk boundary remain unknown rather than inventing rounding rules.

## Geography, time and severity

One reconciled state crash has at most one canonical segment or intersection. Matching reuses the maintained road matcher with name, coordinate and junction corroboration. Stable IDs and shared physical geometry prevent duplicate canonical allocations. Connected segment IDs are contextual relationships, not extra crashes on each approach. Current inferred leg count needs review. Provider signal membership establishes a roster match, not historical control state or phase.

Nearby intersection context extends 250 feet for review. This is **not** a universal warrant study boundary. Ambiguous matches and nearby context cannot enter confirmed lower counts. Rule-specific approach/crossing analyses require a particular reviewed approach/crossing; intersection-wide records cannot establish those warrants. The initial release has segment and intersection entities; detailed approach/crossing inventories are future inputs. Boundary-adjacent UDOT records supplement the city-filtered Portal, with uncertain membership retained. See `membership.json` for each relationship and its basis.

All windows use local occurrence dates and explicit half-open `[start, endExclusive)` intervals, with calendar-month arithmetic for 12, 36 and 60 months. Conflicting dates expand possible membership. Fatal, suspected serious, suspected minor, possible injury and PDO are distinct; unknown severity cannot enter an injury lower bound. Current assessments end at the pinned as-of date. The 61 monthly history entries are three-year **observed burden**, using current geography; they are not historical warrant determinations or a search for every qualifying rolling window. Rebuild with another as-of date for that assessment, with contemporaneous evidence and coverage. No exposure-adjusted rate or individual risk is claimed without valid traffic/exposure denominators.

## Priority and interventions

Review tiers are severe harm, supported criterion, preliminary candidate, or insufficient evidence. The map sorts fatal and serious-injury burden before evidence families and crash count. It shows branch threshold margins rather than hiding them in a composite score. Related crash branches share an evidence family; a high number of overlapping criteria is not independent evidence of higher risk. Zero crashes and gray sites do not mean safe.

Treatment candidates follow the registry rule, current scope and prerequisites. Existing signal-roster sites suppress proposals to add signals/stops/yields. Supplemental lighting, visibility, speed, geometry, access restriction and roundabout considerations need reviewed context; they are not inferred as mandated remedies from a fatality alone. Study recommendations, warrant findings and installation outcomes are separate. Lindon's signal crash finding alongside a preferred access restriction illustrates this distinction.

## Resources and public boundary

| Resource | Purpose |
| --- | --- |
| `datapackage.json` | Version, source pins, dependency fingerprint, as-of date and every resource's hash/size |
| `sites.geojson` | Segment/intersection geometry, attributes, burden, priority and shard reference |
| `assessments-00.json` through `assessments-1f.json` | Per-site tests, evidence bounds, prerequisites, context and monthly burden |
| `membership.json` | Canonical, ambiguous and nearby crash/site relationships |
| `crash-evidence.json` | Minimized state ID, date, severity, collision code, modes, maneuver labels, source references and conflicts |
| `rules.json`, `studies.json` | Source-qualified rules and dated reported agency history |
| `validation.json` | Supplied-input arithmetic and bounded threshold replays |
| `independent-validation.json` | Independent source-count checks, study windows and radius sensitivity |
| `summary.json` | Coverage, assignment exceptions, totals and limitations |

Original workbooks, unit/person rows, narratives, reporter wording, coordinates of individual crashes, credentials and private file paths are not published. The all-mode release is a strict field allowlist. Raw inputs and original source studies remain in private retention. All resources are included in the maintained complete ZIP. Existing versions remain immutable; corrections require a new version, and privacy withdrawal follows the Hub withdrawal workflow. Consumers must not roll back to withdrawn pins.

## Reviewed evidence and resident reports

Optional private evidence intake is `{basis, entries}`. `basis` pins Portal, UDOT, roads and signals. Each entry names `siteId`, `validFrom`, `validUntil`, source URL/reference, `sourceSha256`, locator, and either a context `field`/`value` or `kind: crash-eligibility`, crash ID, rule ID and eligible/ineligible/unresolved value. Conflicting evidence fails preparation. Changed inputs invalidate the reviewed basis. Evidence refers to the study period, not merely the date a report was submitted. Reviewers must retain the actual source behind each hash; the pipeline validates provenance shape and consistency, not the truth of an engineer's judgment.

Streets Watch can supply only reviewed, disclosure-approved exports through this intake. Repeated obstruction, visibility, turning conflicts, yielding, school-period use and failed prior measures can justify measurement or support qualitative findings. No report volume is a substitute for a representative traffic count; a near miss is never added to crash thresholds. No report text is imported automatically, and this initial release includes no resident-report eligibility determinations. The rule registry states which inputs reports could bolster. A reviewed source can document an engineering decision, but a citizen observation alone cannot set engineering approval, local adoption, signal phase or complete crash coverage.

## Initial verification

The initial run reconciled 26,632 Portal and 34,056 UDOT records into 46,950 state identities, including the larger UDOT capture outside Provo. Of 26,808 located Provo identities, 23,180 received a canonical match; 2,534 remained ambiguous and 1,094 unmatched. Five identity conflicts and seven records with any source conflict remain unresolved. There are 4,484 eligible segments and 2,331 intersections, and 26,760 minimized evidence records including nearby context.

Seven independent case checks reproduced reported totals/coded angle counts; they do not independently prove the City's eligible subset. The [validation report](../research/traffic-warrant-model-validation.md) distinguishes count replication, supplied-input replays and reference-only audit findings. All full current warrant results remain unknown without local adoption and dated control evidence. This is a useful screening release, not a declaration that every site meets or fails a warrant.

Release 1.0.1 explicitly adds typical-day evidence to the four-hour signal curve evaluation. All current full results remain unknown; the prerequisite is now included in each affected missing-evidence list. Release 1.0.0 remains an immutable prior pin.

## Study-request screening (1.1.0)

`screeningBranches` and `studyCandidates` are independent exploratory outputs for requesting city studies. Engineering approval, verified local adoption, dated controls and completed correctability reviews are **not gates** for these leads. Existing full-warrant assessments remain separate and unchanged. Candidate discovery does not predict the outcome of a city study.

For crash thresholds, the producer reuses the registry's 12/36-month branches, counting angle/pedestrian patterns (right-turn maneuvers for no-turn-on-red) plus explicitly reviewed eligible crashes. `assigned` excludes uncertain membership, source conflicts, conflicting window dates and unknown injury severity in injury branches. `possibleAdditional` preserves those uncertainties. Each branch carries IDs, threshold, margin, pattern and `reached / possible / below`. Below means only below in recovered pattern records, not a failed full warrant. Unknown leg counts expose both three/four-leg scenarios with an assumption flag. Inferred known leg counts still need field confirmation. Injury branches include all specified injury severities, not only fatal/serious crashes. Source provisions and windows are linked through rule IDs; arithmetic margin is not treatment effectiveness.

Threshold matches generate potential stop/signal/no-turn-on-red study candidates. A known signal roster match changes a signal candidate to an operations/phasing review and suppresses new stop-installation leads; it does not establish dated phases. Left-turn, pedestrian/bicycle and dark-condition records additionally generate protected-left, crossing-enhancement and lighting leads. These are qualitative hypotheses with no invented numerical thresholds. Turning right does not establish turning on red; bicycle/pedestrian involvement does not prove a crossing movement; darkness does not prove deficient lighting. No crash-only speed, sight-distance, geometry or roundabout recommendation is invented without relevant evidence. A fatal/serious crash separately supports a site safety review without selecting a treatment.

Confidence describes **merit for a study request**, not the probability of meeting a warrant or preventing a collision. Version 1.1.1 corrects the original blanket low ratings for qualitative leads and the phase/geometry confidence caps. Every intervention uses the same local screening rubric, applied only to its assigned evidence within its observation window:

| Support | Evidence for requesting a study |
| --- | --- |
| High | At least one assigned fatal/serious-injury crash in the candidate pattern, an assigned pattern count reaching a comparison threshold, or at least three assigned pattern crashes. |
| Moderate | One or two assigned pattern crashes without either high-support condition. |
| Low | Only uncertain records support the candidate. No assigned pattern crashes. |

The three-crash recurrence guide is a Hub triage convention, not a threshold from FHWA/UDOT, a new numerical warrant, a statistical confidence level, an exposure-adjusted risk measure or an independently validated prediction. It does not claim three crashes prove a particular remedy. Severe harm strengthens investigation of an already identified pattern; it does not generate unrelated treatments. Confidence never increases because of uncertain records alone. Site/time/source conflicts and unknown injury severity remain excluded from assigned evidence as before.

`confidenceReason` explains the positive study-request evidence. Candidate `evidence.pattern` explicitly identifies the recorded pattern rather than claiming preventability; `severeAssigned` counts assigned fatal/serious records within that same candidate/window. `questions` separately lists missing evidence and conditions for the agency to resolve, including directions, phases, geometry, traffic exposure, study boundaries and control changes. Missing treatment-selection evidence does not cap study-request support. A high rating for no-turn-on-red, for example, can justify investigating recorded right turns without establishing that those turns were on red. Candidate membership and counts, full-warrant statuses and legacy fields retain their meanings. `studyInterventions` and `studyCandidateCount` index leads. No resident wording or new private fields are released.

Verification for 1.1.0: two independent builds produced the same manifest/resource hashes; all prior full assessments and monthly histories were unchanged. Seven new regressions cover missing gates, uncertain membership/geometry, existing signals, right-turn phase uncertainty, qualitative leads, severe harm, injury/date boundaries, deterministic evidence ordering and reviewed exclusions. Both Hub and crash test groups passed. Existing historical-study arithmetic and independent count validations are preserved; they are not validation of these exploratory treatment hypotheses.

Verification for 1.1.1: two full builds produced identical manifest and resource bytes. All 2,207 candidates retain their membership, prior evidence counts/IDs, windows and comparison branches. All site geometry, crash/membership resources, full assessments, monthly histories and historical validation outputs remain unchanged. Ten screening regressions and both complete test groups passed (56 Hub tests, nine unavailable fixtures skipped; 260 crash tests, one unavailable fixture skipped). All candidate families use the shared rubric; tests cover zero/one/two/three assigned records, severe versus uncertain severe records, unknown phases/geometry, source conflicts and date boundaries. This verifies implementation, not calibration against future agency decisions.

## Review method 1.1.0 (separate from release numbers)

The working definitions and evaluator apply to new analyses. Preserve all published bytes and label the method and evidence versions independently. A fresh approved release and explicit adoption are needed to change published results.

- Signal 4 and 5 accept a particular crossing, including midblock. Identify the actual crossed street, parent geometry and current control. A segment ID alone cannot establish a crossing. For Signal 3 delay, record STOP on the measured approach. For Signal 9 verify STOP or YIELD at the rail approach. Supply reviewed approach control in `existing_control` (stop, minor-stop, all-way-stop, yield or uncontrolled). Never derive this from a roster miss.
- For paired hourly tests, `hourly_coverage_complete` attests that the study covered all candidate hours for a negative. Eight observed pairs can establish a positive. Supply one representative day with unique simultaneous hours. For Signal 7, `signal_7_volume_met` is an optional dated complete worksheet covering both alternatives. Otherwise use vehicle pairs and `signal_7_pedestrian_met` for the separate 80% pedestrian comparison. Document qualifying movements, observance and enforcement. Missing alternatives remain unresolved.
- For the ordinary uncontrolled treatment matrix, return a level only if all feasible ADT and median cells agree. At 12,000 consider both bands. Level C leaves the safety-concern route open. Do not use a level as device qualification.
- The private review packet carries the unmodified pin catalog and missing fields separately from the revised definitions. Use the PSW register to resolve branches, scope and measurements. The public dataset has no new crossing geometry, intervention verdict or event-to-map crosswalk from this command.

## Private window comparisons

The evaluator keeps the latest cutoff as the sole basis for current status, candidate selection and priority. For on-demand assessments, `details.crashWindows` retains each supported crash-count alternative with its original threshold, injury filter and comparison. The public package builder disables the additional private comparisons. No existing pin changes.

Each branch compares the latest complete interval ending at the exclusive cutoff, the same duration ending on January 1 of the cutoff year, and all daily endpoints whose complete interval fits inside the preceding 60 months. Calendar durations use local occurrence dates and clamp month ends. A rolling span covers every exclusive endpoint from firstEndExclusive to lastEndExclusive inclusive. Counts and IDs are constant throughout, with dates shown for the first endpoint. Recompute the start by subtracting the branch duration from any chosen endpoint. The summary gives first and last hits and endpoint counts for minimum tests. Overlapping endpoints are not independent observations. For maximum tests use the comparison and bounds directly.

These are conditional numerical comparisons under the supplied profile and eligibility. Review dated changes separately and avoid applying present controls retroactively. Earlier negative results require explicit five_year_coverage_complete evidence. Never infer this from a complete latest interval. Neither a pattern match nor a historical threshold establishes a current warrant. Keep unresolved membership, prerequisite gates and injury-only alternatives separate.
