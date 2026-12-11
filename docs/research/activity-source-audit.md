# Activity source and validation audit — December 10, 2026

This audit supports the distinct [activity dataset](../datasets/provo-active-transportation-activity.md).
It is not an agency validation, reuse grant or proof of representative citywide coverage.
Sources and thresholds are versioned in the dataset definition; raw evidence stays private.

## Acquisition and coverage

Verified the canonical November 8 research receipt and every imported response hash. A fresh
December 10 capture used complete before/after ArcGIS ID inventories and 100-ID pages.
The original 500-ID query failed with HTTP 404; the smaller requests completed, retaining
both the failed attempt and its completed checkpoints. Current feed counts are 3 UDOT sites,
50,389 UDOT rows and 32 MAG sites. There are only 27,350 unique native UDOT measurements:
23,039 are repeated identically under another ObjectId. Summing the raw feed would inflate
activity. No conflicting duplicate count was found. Duplicates are represented once, with
both IDs/hashes retained. The live feed adds no dates beyond the November capture.

| Device | Native rows after deduplication | Actual dates | Intervening missing days | Meaning |
|---|---:|---|---:|---|
| 100005179, River Trail at 1300 W | 11,049 | 2016-02-24–2026-05-30 | 66 | Undefined mode; combined passages, no defensible mode split |
| 100038865, University southbound | 8,436 | 2018-08-27–2026-05-14 | 2 | Bicycle passages; disputed July 2025 onward |
| 100038866, University northbound | 7,865 | 2019-02-13–2026-05-14 | 26 | Bicycle passages; some dates lack buckets |

All three have complete daily buckets in every month of 2023 and 2024. A recent service
edit timestamp is not a recent observation. Station last-data metadata also differs from
observed maxima. The feed is stale for contemporary activity monitoring despite successful
December retrieval. No backcast or extrapolation after its observed support is supplied.

The three pilot signals (6444, 6412, 6611) now have 274, 274 and 273 retained daily PEDAT
values respectively. Maxima are December 3, December 3 and December 2; daily history remains
gapped. December 9 controller windows returned phase-level data. The Provo-area roster has
259 configurations for 124 identifiers; the pipeline exports configuration intervals and
polygon membership, not a claim that every identifier supplies usable activity data.
The selected three are a pilot, not the whole Provo street-crossing population.

## Geography, duplication and history

Pinned boundary: `provo-bicycle-traffic-stress` 1.1.0 `boundary.geojson`, SHA256
`77dfbdbe73a0e9002caa560cd1623fdaaedd39d53429583cfe61786f7a21deea`.
All three UDOT device points are inside. MAG IDs 2/42/43 match their names and coordinates;
they are alternate provider summaries, not additional sensors. University NB/SB share a
physical corridor group. MAG College Connector at Carterville (ID 17) and Orem SR-52 (ID 5)
are outside this Provo polygon. Their annual values remain regional references.

The [College Connector report](https://magutah.gov/static/files/transportation/active_transportation/Trail%20Counters/College%20Connector%20Trail%20Counter%202024.pdf)
corroborates 43,140 for 2024 but supplies no reusable raw daily series. Its map/report and
annual inventory do not override municipal membership. The trail inventory's “previously
Poplar Lane” description remains unresolved: no verified relocation date/old position was
found in the checked provider metadata or annual reports. Historical continuity stays
unverified, explicitly accepted only for the experimental monitoring interpretation.

## Baseline, significant outliers and sensitivity

The owner accepted imperfect measurements with a ± range and exclusion of strong apparent
malfunctions. Chose 2024 after checking complete overlapping 2023–2024 native buckets, not
by selecting a favorable index result. The fixed panel is River Trail and northbound bike
counter, equally weighted by physical location. Southbound is omitted from the entire
headline panel so losing it cannot silently reweight history. Its July 2025 onward observed
values remain exported as excluded: the annual native 2025 sum is 1,130,195 versus 10,178 in
2024, while the corresponding MAG 2025 value is absent. This corroborates a serious
measurement discontinuity without claiming its physical cause is known.

The same-month spike screen finds no extreme flags in either selected panel site from
2023 onward. Northbound zero runs are flagged for review but not declared broken: low-volume
buckets can legitimately remain zero, and a stored zero alone is not malfunction evidence.
No automatic suppression of genuine event spikes or silent imputation occurs.

Central index values compare like month/day-type/native-bucket strata with 2024=100.
The ± envelope covers leave-one-location-out, reasonable fixed weight alternatives and
coverage alternatives. It does not include unidentifiable common sensor bias, relocation or
citywide representativeness. Alternative 2023 baseline values are separate diagnostics,
not pooled with a different baseline origin. Broad geographic leave-one-area-out is limited
to these two locations; no independent neighborhood sampling frame exists.

## Validation evidence and limits

MAG/UDOT annual differences for the trail are -20, -3 and -10 passages in 2023/24/25;
northbound differences are -1, +1 and -1. Southbound differences are -1 and 0 in 2023/24.
These are dependent provider checks, not independent accuracy estimates. The tiny differences
support reproducibility of source totals, not coverage of citywide travel.

The frozen November PEDAT queries disagree for signal 6444 on May 4: 500.642 in the one-day
request versus 577.037 in the long request. The current monthly request returns 500.642.
The final package retains historical disagreement and changed values in validation/revision
resources. There are 232 changed daily values across the retained/live signal receipts;
query-window differences cannot be cleanly separated from later provider corrections.
Empty raw responses remain unavailable despite zero summaries. December controller plan
metadata includes pedestrian recall on, reinforcing that requests are not a count of people.
[PEDAT research](https://rosap.ntl.bts.gov/view/dot/92779) describes modeled estimates and
ATSPM integration; [push-button research](https://rosap.ntl.bts.gov/view/dot/75586) provides
method context, not calibration of these Provo samples.

Rebuilt and inspected `annual-transportation-counts` 1.0.1, manifest
`8d5ce1e127cfcd6623057b9370971a026ad76c780e108ba00044ae6bf59a0160`.
Its protocol supplies 2019 reconciled two-hour windows, while 2021–2026 published sessions
lack actual dates/durations. Station names include 590 N University, 590 S Freedom and River
Trail/500 N (later Paul Ream Park), not verified identical counting lines for these devices.
Counter bucket clock bounds are also unverified. Therefore no honest matched manual accuracy
score can be calculated from this pin. The initial 1.0.0 candidate had no reconstruction model or artificially
withheld reconstruction performance; method 2.0.0 results are recorded below. No weather/calendar model is fitted.

## Source reuse

Retained December ArcGIS item metadata: UDOT site and observation items contain an
informational/field-verification/no-warranty disclaimer; MAG's license/access-information
fields are blank. Neither establishes an explicit redistribution grant in this audit.
The research reports' availability does not license the operational data. The exact release
and source-specific reuse decisions remain pending. Raw responses and this candidate stay
private. Source registry endpoints/item IDs are sufficient to repeat the check.

## Proposed simultaneous field-count protocol

Before a broader index, verify sensor counting lines, relocation/configuration/recall history,
bucket boundaries and maintenance logs. Sample geographically spread street crossings,
on-street cycling corridors and trails in at least two seasons, weekdays and weekends.
Count the identical line and simultaneous windows, recording modes and directions without
identifying people; retain observed zero separately from interrupted observation. Use paired
independent observers on a subset, record weather/events and device uptime, and compare
held-out locations/windows after fixing rules. Report absolute and relative error by setting,
zero denominators and systematic bias; do not select windows after seeing favorable results.
These are proposed fieldwork and validation steps. No fieldwork or external contact occurred.

## Missing-source validation — method 2.0.0

The owner asked for reasonable trends despite imperfect coverage. The new method preserves
actual observations and the fixed panel, but adds separately labeled index estimates.
A chronological comparison selected the simple seasonal baseline over a scaled peer model
for both sources. Whole-source one-month held-out performance (10 evaluation months):

| Missing source | Combined-index bias | MAE | Original 80% interval coverage | Result |
|---|---:|---:|---:|---|
| River Trail | -1.50 | 4.69 | 10/10 months | Supported for one-month outages |
| University northbound | -9.39 | 14.50 | 5/10 months | Whole-source estimate withheld |

Two/three-month outages have only three/two independent calibration blocks, below the
predeclared five-block minimum. Overlapping windows are not counted as independent evidence.
The 2024 baseline was not used as a held-out prediction target. Model selection and calibrated
whole-source intervals were not adjusted to make the evaluation pass.

For partial periods, tests removed every third day and the trailing half of known months.
Across 10 evaluation months, trail combined-index bias/MAE were +1.05/2.46 points;
northbound +0.88/5.06 points. The original calibration-only interval covered both mask
variants in 8/10 trail months and 7/10 northbound months. Rather than pretending this is
perfect calibration, the published partial-period radius covers the largest observed
calibration/evaluation mask error (29.47 trail or 46.75 northbound site-index points), with
the original undercoverage warning retained. It is a descriptive historical-error envelope;
its use of evaluation errors precludes a fresh independent nominal-coverage claim.

May 2026 can therefore use the remaining northbound observations instead of throwing them
away. The combined estimate is 90.34 with an overall ±26.98 envelope: ±23.38 missing-source
error plus ±3.61 panel sensitivity. Half of the fixed index weight is labeled estimated.
This is neither a zero-fill nor a shift of weights to the trail. Later months with no usable
panel observations remain unavailable. Field calibration, representative citywide sampling
and missing-not-at-random patterns beyond the tested masks remain unverified.
