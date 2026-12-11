# Provo active transportation activity

A distinct, exportable candidate dataset of source-specific walking, cycling and rolling
measurements. It contains an experimental two-location monitoring index with a transparent
± sensitivity range. It does not estimate citywide trips, people or miles.

- [Definitions, units, index, uncertainty and release policy](../../data-definitions/provo-active-transportation-activity/contract.md)
- [Source registry](../../data-definitions/provo-active-transportation-activity/sources.json)
- [Coverage and validation audit](../research/activity-source-audit.md)
- [Refresh, replay and recovery](../operations/activity.md)

No public release has been approved. Initial counter observations end in May 2026 despite a
December refresh; the fixed-panel index is available only through April 2026. Signal samples
are more recent but remain separate measurements without a comparable historical baseline.
Read `index.csv` for central/plus-minus/lower/upper, `observations.csv` for native values and
exclusions, and `site-period-activity.csv`/`coverage.csv` for missingness. A blank index is
unavailable; it is never zero. Plus/minus describes panel/coverage sensitivity, not a
statistical confidence interval or a bound on citywide error.
