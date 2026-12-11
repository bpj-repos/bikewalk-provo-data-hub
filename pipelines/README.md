# Processing libraries

- [crashes](crashes/README.md) is the Python ingestion, matching, normalization, enrichment and query library.
- `incident-map/` contains the JavaScript public-field and geographic validators used during historical map packaging.

- `traffic_stress/` reconciles citywide native bicycle ratings, topology, eligibility and coverage. Its refresh module acquires citywide sources, extracts OSM topology and caches expensive model recipes.
- `activity/` retains provider receipts, normalizes native activity measurements, derives coverage-controlled monitoring indices and sensitivity, and prepares immutable private packages. [Contract and maintenance](../docs/operations/activity.md).

Operator commands live in [scripts](../scripts/README.md). Reviewed schemas and source definitions live in [data-definitions](../data-definitions/README.md).

Activity `missing.py` owns fixed-panel missing-source estimates and chronological held-out
validation; it does not modify native counts or implement consumer crash/activity ratios.
