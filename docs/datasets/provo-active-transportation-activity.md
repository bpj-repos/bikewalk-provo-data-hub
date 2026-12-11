# Provo active transportation activity

A distinct, exportable candidate dataset of source-specific walking, cycling and rolling
measurements. It contains an experimental two-location monitoring index with a transparent
± sensitivity range. It does not estimate citywide trips, people or miles.

- [Definitions, units, index, uncertainty and release policy](../../data-definitions/provo-active-transportation-activity/contract.md)
- [Source registry](../../data-definitions/provo-active-transportation-activity/sources.json)
- [Coverage and validation audit](../research/activity-source-audit.md)
- [Refresh, replay and recovery](../operations/activity.md)

No public release has been approved. Initial counter observations end in May 2026 despite a
December refresh; the observed-only fixed-panel index is available through April 2026. Signal samples
are more recent but remain separate measurements without a comparable historical baseline.
Read `index.csv` for central/plus-minus/lower/upper, `observations.csv` for native values and
exclusions, and `site-period-activity.csv`/`coverage.csv` for missingness. A blank index is
unavailable; it is never zero. Plus/minus describes panel/coverage sensitivity, not a
statistical confidence interval or a bound on citywide error.

Method 2.0.0 extends the candidate through **May 2026** with an explicitly partial-period
estimate (about 90.3 ±27.0, relative to May 2024=100). The earlier observed-only index remains
available through April. Read `availability`, estimated panel weight and quality warnings;
the wider May range is a historical-error envelope, not a confidence interval.
`index-contributions.csv` separates every observed and estimated contribution, and the
missing-source model/validation/holdout resources make the estimates auditable. No crash
ratio or consumer visualization is included in the Hub package.
