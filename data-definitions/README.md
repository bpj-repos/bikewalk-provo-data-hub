# Data definitions

- `provo-active-transportation-activity/` defines native measurements, source rights, fixed monitoring panel, exclusions, sensitivity, field meanings and release policy. [Usage](../docs/datasets/provo-active-transportation-activity.md).

- `annual-transportation-counts/` holds the contract, protocol, field mapping, source ledger and reviewed historical exceptions.
- `safe-routes-to-school/` holds version-specific coverage text and the reviewed campus baseline.
- `provo-bicycle-traffic-stress/` holds the citywide method and public field contract.
- `crashes/city-coverage.json` records reviewed city aggregate coverage and generated package links for the [README table](../README.md#utah-cities-with-crash-data).
- [City crash points](crashes/city-crash-points.md) defines the local map projection, source population, fields, coordinate precision and exclusions.
- `crashes/school-context-v1.json` holds dated campus locations, instructional bells, calendars and evidence for the [private crash context fields](../docs/datasets/crash-darkness-and-school-context.md).
- `crashes/` holds the active source registry, field/derivation/matching catalogs, JSON schemas and retained reference documents.
- `historical-incident-map/historical-v1/` freezes the historical map definitions, source-free receipt and reference captures.

The crash metadata catalog's `export-codes.json` supplements common codebooks for the [readable export projection](../docs/datasets/crash-export-values.md). It does not change received observations or frozen analytical pins.

Reference captures retain original relative names so existing hashes and locators remain reproducible. A captured src/danger_zones/police.py under historical references is evidence. Runnable processing code lives in [pipelines](../pipelines/README.md).

Published package definitions are also retained verbatim in [releases](../releases/README.md). Edits to a shared meaning follow the [ownership contract](../docs/ownership.md) and release review.

- `crashes/road-segments-v1.json` pins the reviewed Provo City source schema, disclosure exclusion, eligibility, length projection and crash-assignment tolerances. Changes invalidate the dependency-driven [segment package](../docs/datasets/crash-road-segments.md).

`traffic-warrants/` holds versioned rule profiles, historical study findings and independent count benchmark definitions. The [dataset contract](../docs/datasets/traffic-warrant-assessments.md) defines their evidence limits.
