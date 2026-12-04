# Traffic warrant model validation

The validation has three separate layers: supplied study measurements replayed through arithmetic/threshold functions, independent queries of retained source crashes, and source-only reported decisions. `validation.json` and `independent-validation.json` preserve the distinction. No score below is a claim of treatment effectiveness or full warrant classification accuracy.

| Study | Source window and analytical extent | Independent result | Limit |
| --- | --- | --- | --- |
| [1460 N / 1500 W, 2025](https://www.provo.gov/DocumentCenter/View/6804) | 2022–2024, 35 m | 7 total, 6 angle | City reports crash criterion met; angle does not independently establish correctability |
| [Same site, 2026](https://www.provo.gov/DocumentCenter/View/10913) | 2023–2025, 35 m | 9 total, 9 angle | Repeated site, not an independent validation location |
| [890 S / 1100 W](https://www.provo.gov/DocumentCenter/View/1847) | 2021–2023, 35 m | 0 | One nearby record enters at 76.2 m; study boundary matters |
| [560 S / 2470 W](https://www.provo.gov/DocumentCenter/View/1845) | 2021–2023, 35 m | 0 | Crash criterion denied; this does not deny every possible treatment |
| [100 S / 1000 W](https://www.provo.gov/DocumentCenter/View/4566) | 2022–2024, 35 m | 2 | Crash criterion denied, visibility criterion supported a stop |
| [Lindon SR-129 / 700 N](https://www.utah.gov/pmn/files/1117829.pdf) | 2022-03-26 to before 2023-03-26, 76.2 m | 6 angle among 8 total | At 35 m only 5 angle appear; exact eligible IDs/diagram unavailable |
| [West Point SR-193 / 4500 W](https://www.utah.gov/pmn/files/1202457.pdf) | 2019-01-01 to before 2024-08-29, 76.2 m | 1 total | Study's explicit 250-foot extent; 2024 incomplete; no signal crash warrant |

The five Provo comparisons use city-filtered Portal data. Lindon uses the separately retained all-mode UDOT capture. West Point uses a retained explicit all-mode ArcGIS acquisition for 2019–2024, with returned feature IDs checked against the service's complete ID query. All measurements have input hashes. The 35 m Provo radii are analytical assumptions, not recovered City study boundaries; sensitivity outputs retain 15, 35, 60 and 76.2 m results. Count agreement is therefore conditional, not conclusive recovery of the original study population.

Lindon's 2024 intersection-control evaluation references a November 2023 signal study and six correctable crashes. It nevertheless prefers a 3/4 access restriction over a signal. The model retains that agency finding and recommendation separately. The structured crashes reproduce six angle records but cannot demonstrate the exact six eligible records or the causal claim that a signal would have prevented them.

The [2025 legislative UDOT audit](https://le.utah.gov/interim/2025/pdf/00002824.pdf) reports 58 selected studies: 21 positive and 37 negative. Its matrix was transcribed into 58 reference rows, retaining warrant omissions, conditions and source locators. Twenty rows contain parsed positive findings, leaving a discrepancy with the narrative's 21. This remains explicitly unresolved. The sample includes all 2023 studies plus 2024 studies without warrants met; it is not representative. No accuracy percentage is calculated from it, and source-only rows are not counted as independent validation passes.

Study partitions are bookkeeping for later validation, not a claim of a completed blinded holdout. Repeated location groups must remain together when introducing new evaluated models; aliases and geography need reconciliation before a statistical holdout is used. The first release validates available components only. It does not validate every rule, full engineering judgment, construction outcome, or crash reduction after treatment.

Automated regressions cover three-valued logic, exact time boundaries, thresholds and OR branches, injury severity, incomplete coverage, source conflict, uncertain membership, phase/approach requirements, simultaneous hourly counts, crosswalk scoring/field gates, rural school bands, source-label equivalence, evidence expiry and frozen positive/negative study cases. Full Hub and crash test groups run before registration. Independent deterministic rebuild and exact input-change rejection protect repeatability; they do not replace field verification.
