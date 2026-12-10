# Validation and maintenance

Validated December 9, 2026. This is the maintainer's answer key; runtime agents read the input cards, not this file. The package tests whether an agent can recover supported study grounds and sensible scopes with the supplied sources. It does not measure installation effectiveness or the probability that the City will approve a treatment.

## Comparison with Provo decisions

| Official study and result | Expected count-free result | Observed validation |
|---|---|---|
| [1460 N / 1500 W, 2025](https://www.provo.gov/DocumentCenter/View/6804), pp. 13–16: crash criterion met; enhance two-way stop and restudy | A1 support permits several control/visibility options; it does not compel all-way stops | Independent 2022–2024 query reproduced seven total/six angle. This is historical calibration, not a separate fresh-agent trial. |
| [1460 N / 1500 W, 2026](https://www.provo.gov/DocumentCenter/View/10913), pp. 9–12: crash and other-factors criteria met; recommend all-way stops | Likely A1 support from prepared crossing mechanisms, with northbound conflicts prominent; intersection-control study | Fresh agent recovered that result and seven-of-nine northbound movement emphasis. It distinguished eight assigned plus one possible Hub event from the City's nine and the independent nine-event radius query. |
| [100 S / 1000 W](https://www.provo.gov/DocumentCenter/View/4566), pp. 9–11: visibility supports replacing yield with minor-road stops; northwest/southwest parking restrictions | M1/P2 visibility support; two crashes below numerical branch; no A2 after-stopping finding | Fresh agent identified the affected corners and southbound view, supported minor-road-stop/parking scope, and did not call it an all-way sight warrant. |
| [890 S / 1100 W](https://www.provo.gov/DocumentCenter/View/1847), pp. 13–15: retain existing minor-road stop | Negative crash/sight inputs; no new control recommendation | Independent replay reproduced zero in 2021–2023 at 35 m. One event enters at 76.2 m; boundary sensitivity is retained. |
| [560 S / 2470 W](https://www.provo.gov/DocumentCenter/View/1845), pp. 13–15: no all-way grounds found | No supported intervention request from prepared inputs | Fresh-agent transfer run produced that result using zero recorded crashes and good sight. Current GIS aliases did not override the historical four-leg configuration. |
| [500 N / Freedom](https://www.provo.gov/DocumentCenter/View/10119), pp. 18–24: protected turn arrows, lighting and accessible signal/crossing upgrades proposed | Turning/crossing-conflict and nighttime study; protected-turn operation, lighting and crossing alternatives within scope; no invented event phase | Fresh agent recovered nighttime and turning/crossing scope, with 19 assigned events, ten dark and three AT events. It did not claim a signal-installation or RTOR warrant. |
| [Windsor / Imperial](https://www.provo.gov/DocumentCenter/View/4505), pp. 10–12: special-problem yield option and directional signing | Y1/P5 grade/curve/winter-departure scope; no ordinary volume-based yield result | Fresh agent recovered winter-departure/Y1 scope, two assigned events and decoded snowing with ice/frost versus snow surfaces. |
| [500 N corridor, 500–900 W](https://www.provo.gov/DocumentCenter/View/10914), pp. 4, 9–10: school crossing at 850 W and westbound left-turn lane at 900 W proposed | Bounded corridor/access scope; neither exact treatment is independently warranted by the supplied aggregates | Fresh agent selected seven segments/seven junctions and produced a bounded scope, keeping endpoint harm separate and declining exact crossing/turn-lane warrants. |

The two 1460 N studies are one location family. Different recommendations in consecutive studies demonstrate why the playbook allows a treatment range. The transfer source was already known before rule drafting; it is not a statistically blinded holdout. Qualitative inputs copied from studies validate the agent's application, not independent rediscovery of the City's observations.

## Evidence and runtime checks

Three fresh-context agents initially received only the runtime package and requested locations/periods. They executed site discovery, hashed resource extraction and relevant private structured-field joins. Their reports are retained privately under `private/reviews/2026-12-09-mock-study-validation/`: `agent-crossing.md`, `agent-signal.md`, and `agent-visibility-transfer.md`. The follow-up report `agent-corridor-weather.md` covers two more cases, for six location runs in total. No runtime agent was asked to interpret original study diagrams, photographs or crash narratives. No PSW media was fetched.

The independent source replay separately reran all seven existing benchmark cases with zero failed count checks, including five Provo study records at four locations. Lindon and West Point are supplementary external comparisons, not Provo validation. See [the original validation method](../traffic-warrant-model-validation.md) for boundaries, source populations and limitations. The 35 m Provo circles are analytical extents, not recovered City study boundaries or proof of correctability.

The local/live manifest comparison matched exactly. Private receipt paths and hashes resolved. Public PSW discovery, concern detail and report narrative routes worked without credentials. Discovery returned 44 items and has a 50-item cap; no exhaustive absence claim is allowed. A synthetic narrative test kept one specific turning/crossing observation, merged its duplicate, and rejected a generic complaint and a photo-only report. Synthetic observations were labeled and never added to crash totals or presented as actual reports.

Testing found and corrected two usability defects: the weather example needed the existing code decoder rather than a nonexistent label field, and the extraction output exposed current assessment profiles that could distract from historical inputs. The helper now returns only basic site attributes, geometry and evidence, excluding model conclusions. A dawn-coded record with an afternoon occurrence time is retained as a source inconsistency; instructions prohibit silently resolving that mismatch or using it as a combined light/hour pattern.

Automated helper checks cover cross-site event deduplication, uncertain/source-conflicted membership, exclusive end dates, leap-date arithmetic, rejection of unknown sites/future cutoffs, and modified-resource checksum rejection. Local extraction works without a network connection because it reads the pinned package. This is the offline fallback, not a promise that public services never change.

Repository verification: 60 Hub tests and 260 crash tests passed using the existing virtual environment, with no skips. The first Hub invocation used macOS system Python and failed on missing dependencies/older Python; rerunning with `.venv/bin/python` and the documented crash-module path resolved those environment errors. Commands:

```sh
BWP_SOURCE_REPO=/Users/test/Documents/ChatGPT/bikewalk-provo PYTHONPATH=.:pipelines/crashes/src .venv/bin/python -B -m unittest discover -s tests/hub -t .
PYTHONPATH=.:pipelines/crashes/src .venv/bin/python -B -m unittest discover -s tests/crashes -t .
```

The corridor run verified deduplication: 56 membership rows became 42 unique 2023–2025 events, 35 assigned and seven possible. Its scope includes endpoint junction populations; 23 assigned events are at 500 W, including both serious events. This is deliberately different from the unrecovered City boundary, not a failure to reproduce a claimed identical population. The maintainer caught and corrected an endpoint prose count (eleven angle events, initially written as ten); instructions now require partition totals to reconcile with helper output. The treatment scope was unchanged. The corrected weather recipe was exercised successfully on the Windsor events; one source surface is Ice/Frost and the other Snow, both under Snowing weather, preserving the difference from the City's generalized snowy wording.

## Refresh and acceptance

Maintain fixed source excerpts, pre-analyzed visual facts and dated study outcomes separately from changing data pins. On a source refresh:

1. Verify manifest/resource checksums, schemas, temporal coverage and concrete local/public retrieval routes. Exercise the documented commands in the intended environment.
2. Recheck official criteria and page locators. Preserve the edition used for historical comparisons. Update prepared cards when geometry/control changes; do not overwrite historical conditions.
3. Admit a new rule only when every decisive input has a verified route. Otherwise keep it in the maintainer exclusion register, not the runtime report's unfinished work list.
4. Rerun positive, negative, visibility, signal, weather and corridor cases. Check period/boundary handling, mode separation, deduplication and narrative filtering. Do not tune results simply to match a past treatment choice.
5. Run both Hub and crash test groups for shared changes. Record results and differences here, update the operations/system-design pointers, and preserve published release bytes.

Acceptance means a new agent can produce a completed, bounded brief from the package: traceable findings, explicit applicable rule or pattern, relevant approaches/elements, and an officially supported intervention range. Formal criteria remain narrower than qualitative study candidates. Missing private access removes optional hour/weather analysis; it does not create an unfinished warrant. No dataset, signal configuration, City request or PSW message is modified by this procedure.


## Context coverage correction, December 9, 2026

The [coverage audit](context-and-coverage.md) added routine Safe Routes source retrieval, fixed scope decisions for plan features and bicycle context, non-count turn-on-red explanations, and a separate maintenance pathway. These extend scope selection; no new full school warrant is claimed.

Actual pinned-data checks:

- 1460 N/1500 W returns three Westridge route records, two mapped crosswalk points, eight nearby route-stress segment records and four crossing annotations. They are plan/context records, not numbers of children or independent crossings. Existing historical crash/control conclusions remain separate.
- 500 N/Freedom returns one nearby route and one signal plan point, with school labels Timpanogos and Provo Peaks attached to their respective records. Do not claim each school's route crosses there merely because a plan point is nearby.
- The same 1460 N query as of 2025-01-01 returns no future-snapshot context. Historical prepared cards remain the source for that period.
- Real mapped guard, pickup/dropoff and bus-loading points were recovered near sites `provo-city:265260`, `provo-city:263957` and `provo-city:262703` respectively. A nearby planned Treeside route at `provo-city:262831` was correctly excluded.
- All five school-context resources passed manifest checksum verification. The live manifest matched local SHA-256 `ebe23b6bc175e91e74134249f8f8d0cf70ec78ba247a00f39c7a9ec5fd40c2d3`.

Five new automated tests exercise route joins/duplicate site scope, future/planned-campus exclusion, distant/unapproved features, null stress dates and checksum rejection. Actual-data testing caught nullable `sourceDate`; the helper now omits that undated annotation without losing the underlying approved route. Retained receipts: `private/reviews/2026-12-09-mock-study-context/`. The added maintenance/turn-on-red guidance is an official-source extension, not an independently reproduced Provo installation decision.

After this correction, all 65 Hub tests and 260 crash tests passed with no skips in the existing virtual environment. Relative documentation links and Git whitespace checks passed. No published dataset bytes changed.
