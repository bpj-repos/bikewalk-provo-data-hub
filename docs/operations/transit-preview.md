# Standalone transit use preview

The December 10, 2026 owner request is a local, static resource separate from crash
Trends. Five views appear without filters, selectors, tabs or live browser requests:

1. Monthly weekday boardings at Provo bus stops and Provo Central rail station.
2. Every Provo-serving bus route/mode history in aligned small multiples.
3. All historical bus stop codes by month in a fixed-scale weekday heatmap.
4. Weekday/Saturday/Sunday bars for the 12 busiest eligible bus stops.
5. Seasonal lines for the latest three full common calendar years, all visible.

Shortlist: static stop map; boardings versus alightings; service supplied versus
usage; hourly stop profiles once suitable observations are obtained. No inferred
hourly counts or crash comparisons are included.

## Input and calculation contract

`scripts.build_transit_preview` accepts a retained UTA research snapshot directory
and a new output directory. The snapshot contains `sources.json` and the four CSV
files named in the script. Each receipt entry binds filename, source URL, source
filter, row count and SHA-256. The builder verifies all hashes/counts, parses
nonnegative finite boarding values, rejects duplicate identities and unknown day
types, and retains blank values. It uses the Python standard library only.

Bus identity is stop code/month/day type; rail identity is station/mode/month/day
type; route identity includes route code AND provider mode. Provider classification
changes remain separate, including overlapping 805 records. Stop routes are labels,
not a reason to multiply stop boardings. The latest location snapshot is verified
but does not filter historical membership. Names use the latest historical row.

The bus headline sums reporting WKD stop averages per month; it is not a fixed-panel
index, total monthly ridership or unique-person count. Unknown numeric values
withhold that month's sum; absent stop rows cannot establish expected service.
Rail remains separate. Zero-baseline chart scales are independent and labeled;
missing months break lines. Heatmap bins are zero, (0,10], (10,50], (50,200],
(200,500], and >500, shared across every stop. Missing cells are hatched; no-service
and unavailable observations cannot be distinguished from this source alone.

The comparison year is the latest calendar year containing all 12 monthly bus and
rail headline values. Each stop/day-type bar requires 12 values and uses their
equally weighted mean, NOT an annual total or a day-count-weighted mean. Top stops
are selected by that year's complete weekday mean, so weekend-heavy stops can be
outside the shortlist. Seasonal charts show the last three eligible common years.
All 203 historical bus stop codes remain visible in the heatmap, alphabetically.

## Build, update and serve

Set `TRANSIT_SNAPSHOT` to the retained directory. On this Mac the verified original
is in the canonical BikeWalk repository under
`docs/research/transportation-source-snapshots/uta-2026-11-07`.

```sh
python3 -m scripts.build_transit_preview "$TRANSIT_SNAPSHOT" build/transit-preview-v4
python3 -m http.server 8841 --bind 127.0.0.1 --directory build/transit-preview-v4
```

The output is self-contained `index.html`, `audit.json`, and `chart-data.json`.
Only that generated directory is served; private inputs are never exposed by the
preview server. The page has no JavaScript or remote runtime dependency.

For an update, acquire and review a fresh snapshot with the same documented schema,
complete source-ID/count verification and checksummed receipt; rebuild into a new
directory and review changed periods/membership before switching the preview.
This command does not acquire fresh records, install a schedule, publish a dataset
or modify a consumer app. Keep the prior input/output for reproducible rollback.
Restore source snapshots separately from Git. Do not substitute refreshed bytes
under an old receipt or overwrite an existing build directory.

This is a Hub research prototype, not an approved public release. Future public
data publication uses the normal contract, manifest, complete ZIP, source-reuse
review and catalog verification. Final application hosting/adoption is separate;
the crash Trends page and existing public pins are unchanged.

## Evidence and limits

The retained November 7 capture contains 32,123 bus stop rows (81 months,
January 2020–September 2026), 228 rail rows (weekday and Saturday series each span
112 months, January 2017–April 2026), and 1,976 route rows. Four rail Sunday records
do not establish continuous Sunday service or observation. The builder creates 16
route/mode panels. Monthly weekday reporting bus-stop membership varies 175–192.
Latest full common calendar year is 2025. This corrects the earlier chat assessment
that local history was wholly unverified: live queries remain unavailable, but the
retained extracts have verified receipt hashes and source-count documentation.

UTA's current layers warn that ridership is under validation. No independent count
accuracy or imputed-observation percentage is established. A pronounced November
2025 bus dip remains in the source; no cause or correction is inferred. Current
service, stop moves, historical identity continuity and hourly profiles are not
verified by this prototype.

Focused tests cover source checksum rejection, isolated observations, gaps versus zero, missing complete-year means, separate route
classifications and avoiding duplicate counts for multi-route stops. A real-data
reconciliation checks all 193 derived monthly bus/rail values against the retained
graph-ready summary. Desktop and narrow-screen browser review covers all five
sections, with source labels and missing-data notes visible. No production
deployment is part of this request.
