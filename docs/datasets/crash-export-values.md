# Readable crash export values

The hub owns translation of source categories. `danger_zones.crash_labels.export_values(table, values)` produces a separate readable projection for Streets Watch's crash-map importer. Received workbooks, managed collections, normalized analytical records and published historical pins retain their original codes and source labels. No observations are merged or reclassified by this export operation.

In the readable projection, a supplied nonempty companion label replaces its base value and the companion field is omitted. Catalog bindings handle differently named companions such as `roadwayContribCircumstances_label`. A label without a corresponding code column becomes its own base field, so the second roadway circumstance is retained. County code/name aliases retain their separate provenance; the exporter does not assume they are interchangeable.

When a companion label is absent, the field's codebook supplies the value. Existing common codebooks are reused. [Supplementary export codebooks](../../data-definitions/crashes/catalog/incident-metadata/export-codes.json) cite the checksummed retained 2021 field tables/dictionary and the 2026 manual. Leading zeros are interpreted only inside categorical fields. Crash IDs, route identifiers, vehicle numbers, counts, ages and measurements are not decoded as categories. Missing values remain missing. Supplied labels take precedence, including legacy labels and source-recorded Unknown values; this projection does not silently correct disputed source labels.

An unsupported numeric category becomes `Unmapped code: VALUE`, not an invented meaning or an observed negative. Current unresolved examples include route direction/type `0` and driver/nonmotorist circumstance sentinel codes without a verified field-specific definition. Reporting these gaps does not change private source values. New deliveries or code versions need evidence and regression coverage before extending a mapping.

## Migrate an existing Streets Watch snapshot

Use the pinned crash Python environment from the hub root. This requires only the already minimized public projection, not credentials or private source workbooks:

```sh
PYTHONPATH=.:pipelines/crashes/src python -B -m scripts.migrate_crash_map_labels \
  /absolute/path/to/streets-watch/data/crash-stress \
  private/candidates/YYYY-MM-DD-crash-label-migration
```

The script verifies current map/details against their immutable version, folds and decodes exported fields, and writes a new candidate with map, compressed details, immutable version and `migration.json`. The report records old/new pins, input/output hashes, definition/tool hashes, changed-record count and unmapped fields. Only record section fields change; geometry, membership, IDs, years, filter categories, associations and privacy exclusions stay intact. Duplicate displayed aliases are coalesced only when equal; conflicting duplicates stop migration. Repeating transformation of a migrated snapshot yields the same version and bytes.

Review the candidate, then repeat that command with `--apply`. This checks candidate bytes and refuses a changed source or replacement of an immutable version. It writes the new immutable version first and switches the current map last. Repeat apply is safe, including recovery after details switched but before the map pointer changed. Retain earlier version files. Existing shared links continue to resolve their old evidence. The output directory must be new for preparation; apply can reuse its verified report. A corrupt source, candidate or conflicting immutable destination fails without switching the current map.

The source manifest is a dataset identity/checksum mechanism, not an approval signature. Run only against the intended checkout and a reviewed candidate. Local adoption does not deploy the app. Commit the two current files, new immutable version, importer and summary-reader changes together, then follow Streets Watch's required checks and deployment workflow. Its summary reader must accept readable base fields as well as historical companion fields so old pins remain usable.

For future imports, make the hub pipeline available with `PYTHONPATH=/absolute/path/to/hub/pipelines/crashes/src`. Streets Watch's minimized projection calls the same `export_values` function. The deployed app reads its bundled version and has no runtime dependency on this checkout. The raw query engine and analytical code predicates retain their existing source-code semantics.

## Prepare recorded-lighting categories for a local preview

`danger_zones.crash_labels.export_darkness(records)` projects the source-qualified lighting fields through the same group classifier as the private managed collection. The returned `category` is `dark-lighted`, `dark-not-lighted`, `dark-unknown`, `daylight`, `dawn/dusk` or `unknown`. Its evidence and conflict reasons follow the [darkness contract](crash-darkness-and-school-context.md#lighting-categories-and-young-children).

Prepare a new minimized candidate with `python -m scripts.prepare_crash_map_lighting SOURCE NEW_CANDIDATE`. It verifies the source's immutable map/detail snapshot and attaches scalar `darknessCategory` to every crash feature and detail. Its new dataset pin covers the modified bytes. The output contains a migration report, map, compressed details and new immutable version. `--apply` uses the existing checksum-verifying local adoption helper, including interrupted-apply recovery and preservation of old versions. Reprocessing an adopted snapshot reproduces the same data pin. The consumer's future importer calls `export_darkness` at build/import time and persists the scalar. The map reads that persisted value. The November 11 owner request requires a local preview before publishing this candidate.

The same preparation command also persists `youngChild` and `bikeLane` boolean/null properties using `crash_labels.export_person_context(records)`. Both map features and minimized details receive the same flags. Future imports call that shared helper beside `export_darkness`. Numeric/code and readable-label person records use the same Hub age, role/location and source-conflict rules as the private producer. Unsupported age bands and missing relevant person evidence remain unknown. The [person-flag contract](crash-darkness-and-school-context.md#bike-lane-involvement-and-map-person-flags) defines the population and threshold. The migration preserves every earlier field and immutable pin, and its report identifies all three additions and binds the helper/conversion producer files.

## NHTSA FARS values

The integrated annual crash package carries FARS facts by crash year and FARS
case ID, with state crash IDs where the Hub resolved the same event. Each table
retains all received public fields and repeated rows. The readable view uses
NHTSA's companion CSV labels, then field-specific SAS formats for that year.
It includes the dictionary hash and source documentation link. Codes and
available human-readable field names travel alongside the readable values.
Identifiers, measurements and exact dates retain their literal values except
where the applicable format explicitly labels a sentinel. Blank, unknown, not
reported, not applicable and negative results have distinct meanings.
Multiple-imputation columns retain their separate trial values. They are
model-based estimates and must not be treated as observed test results.

The initial dictionary is built from the official annual SAS archives and the
published auxiliary format program. The source file hashes are included in
the dictionary. The known historical combined vehicle-model mappings and
2021–2024 auxiliary school-bus and towing classifications use documented
supplements in the decoder. Unmapped coded values surface for review. The
integrated public package builder requires the unresolved code list to be empty.
