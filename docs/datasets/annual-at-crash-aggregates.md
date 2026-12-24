# Annual active transportation crashes

[Released Provo data in this repository](../../releases/datasets/annual-at-crash-aggregates/) · [Utah city coverage and downloads](#utah-cities-with-crash-data)

Dataset `annual-at-crash-aggregates` is the Provo annual series. Other cities have separate dataset IDs and share the preparation workflow below.

[Population and migration](../history/annual-crash-migration.md) · [Producer transfer](../history/crash-producer-transfer.md) · [Updates and recovery](../operations/crash-updates-and-recovery.md) · [City mapping quick start](../operations/city-crash-mapping.md)

## Prepare annual active transportation crash counts for a Utah city

1. In the [Utah Crash Data Portal](https://utaps.shinyapps.io/DataPortalAWS/), select the city by its portal name and choose the date range and years. Leave the other filters unrestricted, including county, agency, vehicle type, severity and time of day. Apply the filters and choose **Downloads → Download Filtered Data**. Keep the original XLSX in restricted intake and record its SHA-256.
2. From the repository root, activate the crash pipeline’s Python environment. Set the city, workbook path, received checksum, last reviewed full year and a fresh output path under `private/`. For example, to process a Salt Lake City workbook covering 2010 through provisional 2026, run

   ```sh
   CITY='Salt Lake City'
   WORKBOOK='private/intake/crashes/salt-lake-city.xlsx'
   WORKBOOK_SHA256='replace-with-the-recorded-64-character-sha256'
   PYTHONPATH=.:pipelines/crashes/src python -m scripts.prepare_city_crashes \
     "$WORKBOOK" "$WORKBOOK_SHA256" private/candidates/2026-11-11-salt-lake-city-crashes \
     --city "$CITY" --complete-through 2025 --version 1.1.0
   ```

3. Review `annual.csv`, the 2018-onward CSV if included, the field dictionary, the method and the manifest under the output directory. Each qualifying crash counts once in the total and once in each applicable mode. Selected years can have zero crashes. Partial years are flagged. Keep the workbook private and record the printed manifest pin for release review. [Publication and recovery instructions](../operations/crash-updates-and-recovery.md#prepare-another-utah-citys-annual-crash-series)

4. [Register the package and submit a pull request](../operations/city-crash-data.md#prepare-and-contribute-one-city). Registration generates the ZIP and adds or updates your city's table link. Commit the generated public files on your fork. Once the PR is approved and merged, readers can download the ZIP from the table below.

## Utah cities with crash data

<!-- city-crash-data:start -->
| City | Portal crashes | Portal years | Latest portal crash | UDOT crashes | UDOT years | Latest UDOT crash | Dataset |
|---|---:|---|---|---:|---|---|---|
| Salt Lake City | 3,992 | 2010–2026 | 2026-11-12 | 2,060 | 2018–2026 | 2026-12-17 | [Generated ZIP](../../releases/datasets/salt-lake-city-annual-at-crash-aggregates/1.1.2/salt-lake-city-annual-at-crash-aggregates-1.1.2.zip) |
| West Valley City | 1,625 | 2010–2026 | 2026-12-01 | 854 | 2018–2026 | 2026-12-19 | [Generated ZIP](../../releases/datasets/west-valley-city-annual-at-crash-aggregates/1.1.2/west-valley-city-annual-at-crash-aggregates-1.1.2.zip) |
| Provo | 1,345 | 2010–2026 | 2026-11-12 | 702 | 2018–2026 | 2026-12-16 | [Generated ZIP](https://bikewalk-provo-data-hub.vercel.app/downloads/annual-at-crash-aggregates/2.0.5/annual-at-crash-aggregates-2.0.5.zip) |
| Ogden | 1,340 | 2010–2026 | 2026-10-23 | 754 | 2018–2026 | 2026-12-19 | Not yet available |
| St. George | 884 | 2010–2026 | 2026-11-07 | 604 | 2018–2026 | 2026-12-21 | [Generated ZIP](../../releases/datasets/st-george-annual-at-crash-aggregates/1.1.1/st-george-annual-at-crash-aggregates-1.1.1.zip) |
| Orem | 850 | 2010–2026 | 2026-11-11 | 488 | 2018–2026 | 2026-12-15 | [Generated ZIP](../../releases/datasets/orem-annual-at-crash-aggregates/1.1.1/orem-annual-at-crash-aggregates-1.1.1.zip) |
| Sandy | 774 | 2010–2026 | 2026-11-04 | 412 | 2018–2026 | 2026-12-15 | [Generated ZIP](../../releases/datasets/sandy-annual-at-crash-aggregates/1.1.1/sandy-annual-at-crash-aggregates-1.1.1.zip) |
| West Jordan | 711 | 2010–2026 | 2026-11-12 | 396 | 2018–2026 | 2026-12-10 | Not yet available |
| Logan | 689 | 2010–2026 | 2026-11-11 | 393 | 2018–2026 | 2026-12-11 | [Generated ZIP](../../releases/datasets/logan-annual-at-crash-aggregates/1.1.1/logan-annual-at-crash-aggregates-1.1.1.zip) |
| Millcreek | 687 | 2010–2026 | 2026-11-09 | 361 | 2018–2026 | 2026-12-10 | [Generated ZIP](../../releases/datasets/millcreek-annual-at-crash-aggregates/1.1.1/millcreek-annual-at-crash-aggregates-1.1.1.zip) |
| Layton | 658 | 2010–2026 | 2026-11-11 | 390 | 2018–2026 | 2026-12-17 | [Generated ZIP](../../releases/datasets/layton-annual-at-crash-aggregates/1.1.1/layton-annual-at-crash-aggregates-1.1.1.zip) |
| Murray | 637 | 2010–2026 | 2026-11-10 | 293 | 2018–2026 | 2026-12-19 | Not yet available |
| Taylorsville | 627 | 2010–2026 | 2026-11-11 | 286 | 2018–2026 | 2026-12-20 | Not yet available |
| South Salt Lake | 596 | 2010–2026 | 2026-11-11 | 309 | 2018–2026 | 2026-12-15 | [Generated ZIP](../../releases/datasets/south-salt-lake-annual-at-crash-aggregates/1.1.1/south-salt-lake-annual-at-crash-aggregates-1.1.1.zip) |
| Midvale | 480 | 2010–2026 | 2026-11-06 | 260 | 2018–2026 | 2026-11-23 | Not yet available |
| South Jordan | 382 | 2010–2026 | 2026-10-07 | 232 | 2018–2026 | 2026-12-15 | [Generated ZIP](../../releases/datasets/south-jordan-annual-at-crash-aggregates/1.1.1/south-jordan-annual-at-crash-aggregates-1.1.1.zip) |
| Clearfield | 370 | 2010–2026 | 2026-11-04 | 200 | 2018–2026 | 2026-11-25 | [Generated ZIP](../../releases/datasets/clearfield-annual-at-crash-aggregates/1.1.1/clearfield-annual-at-crash-aggregates-1.1.1.zip) |
| Kearns | 326 | 2010–2026 | 2026-10-31 | 161 | 2018–2026 | 2026-12-11 | [Generated ZIP](../../releases/datasets/kearns-annual-at-crash-aggregates/1.1.1/kearns-annual-at-crash-aggregates-1.1.1.zip) |
| Bountiful | 323 | 2010–2026 | 2026-11-21 | 164 | 2018–2026 | 2026-12-21 | [Generated ZIP](../../releases/datasets/bountiful-annual-at-crash-aggregates/1.1.1/bountiful-annual-at-crash-aggregates-1.1.1.zip) |
| Lehi | 318 | 2010–2026 | 2026-11-13 | 232 | 2018–2026 | 2026-11-13 | Not yet available |
| Springville | 248 | 2010–2026 | 2026-10-17 | 137 | 2018–2026 | 2026-11-19 | [Generated ZIP](../../releases/datasets/springville-annual-at-crash-aggregates/1.1.1/springville-annual-at-crash-aggregates-1.1.1.zip) |
| Spanish Fork | 240 | 2010–2026 | 2026-11-12 | 148 | 2018–2026 | 2026-12-05 | Not yet available |
<!-- city-crash-data:end -->

Coverage figures describe the retained source captures and may be newer than the linked release.

[Run the workflow, contribute a dataset, and check methods](../operations/city-crash-data.md).

## Related crash datasets

The [Provo crash street membership contract](crash-street-membership.md) documents the crash-ID join and release inputs.

The [Provo crash occurrence-time contract](crash-occurrence-time.md) documents local weekday, minute, precision and conflicts.

## Integrated Provo release

When a verified managed collection contains accepted FARS observations, the
integrated Provo builder counts each managed crash once. It uses Portal
municipal assignment where present, with the pinned Provo boundary for located
UDOT and FARS records without a Portal observation. Mode counts use the
Portal classification when available, then UDOT, then FARS. The downloadable
FARS facts retain other source classifications. FARS fatality outcomes preserve person-level sources
and the separate counts of all deaths and deaths of AT participants. An event
can qualify because someone walking, cycling or using another AT conveyance
was involved, including crashes in which only a motorist died.

Release 2.0.0 introduces the integrated population. It backfills FARS for
2010–2024 and recalculates the Provo annual series through provisional 2026.
Earlier releases retain their original population and checksums. The builder
includes the full public FARS facts for crashes located inside the pinned
Provo boundary as a manifest-listed resource. The
associated person, vehicle and supplemental rows use FARS keys scoped to their
case and year. The package does not expose private matching evidence or police
records. See [the FARS label contract](crash-export-values.md#nhtsa-fars-values).
