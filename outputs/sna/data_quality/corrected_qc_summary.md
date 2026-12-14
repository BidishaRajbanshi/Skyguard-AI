# Corrected Data-Quality Summary - Phase 1 Observation Count Reconciliation

## 1. Summary of findings

The Phase 1 reported observation totals (temp=147,357; rhum=147,365; pressure=147,284)
**match the cleaned dataset exactly** when the observation-count columns are summed
over all 12 stations. There is **no discrepancy between the Phase 1 report and the
cleaned dataset**.

The apparent "discrepancy" exists only between **raw NOAA PSV observation counts**
and the **QC-screened cleaned counts**. This difference is fully explained by the
documented quality-control screening step (plausibility range failures + QC-code
screening), which removes suspect observations and records them as missing.

## 2. Independent recalculation from raw PSV files

Raw observation counts recomputed directly from the 12 downloaded GHCNh station-year
PSV files (`data/sna/raw/GHCNh_<station>_2024.psv`):

| Station | Raw rows | Raw temp_nn | Raw rhum_nn | Raw pres_nn |
|---|---|---|---|---|
| INI0000VOBL | 17,398 | 17,396 | 17,396 | 17,396 |
| INI0000VOMM | 17,397 | 17,396 | 17,396 | 17,367 |
| INI0000VOHS | 16,265 | 16,264 | 16,264 | 16,265 |
| INI0000VOCI | 16,374 | 16,371 | 16,371 | 16,304 |
| INI0000VOTV | 17,525 | 17,524 | 17,524 | 17,524 |
| INI0000VOCL | 17,485 | 17,482 | 17,481 | 17,479 |
| INI0000VOMY | 7,614 | 7,612 | 7,608 | 7,614 |
| INI0000VOGO | 10,659 | 10,620 | 10,607 | 10,645 |
| INI0000VOTK | 6,677 | 6,677 | 6,677 | 6,677 |
| INI0000VOAR | 4,094 | 4,085 | 4,081 | 4,082 |
| INI0000VOSM | 5,734 | 5,734 | 5,732 | 5,732 |
| INI0000VOTP | 10,229 | 10,229 | 10,228 | 10,229 |
| **TOTAL** | **147,451** | **147,390** | **147,365** | **147,314** |

## 3. Cleaned dataset observation counts (sum of obs-count columns)

| Variable | Sum of obs_count columns | Non-null station-hours |
|---|---|---|
| Temperature | 147,357 | 81,821 |
| Relative humidity | 147,365 | 81,819 |
| Pressure (altimeter hPa) | 147,284 | 81,806 |

The sum of obs_count columns matches the Phase 1 reported totals exactly:
- temp: 147,357 ✓
- rhum: 147,365 ✓
- pressure: 147,284 ✓

## 4. Source of the raw-vs-cleaned difference (QC screening)

| Variable | Raw non-null | Cleaned (final) | Screened (range + QC) | Explanation |
|---|---|---|---|---|
| Temperature | 147,390 | 147,357 | 33 | 33 values failed plausibility range (−40 to 55 °C) or QC-code screening (spike 's', climatological outlier 'c', etc.) |
| Relative humidity | 147,365 | 147,365 | 0 | No values failed range (0–100 %) or QC screening |
| Pressure | 147,314 | 147,284 | 30 | 30 values failed plausibility range (870–1085 hPa) or QC-code screening |

Verification:
- temp: 147,390 − 33 = 147,357 ✓
- rhum: 147,365 − 0 = 147,365 ✓
- pressure: 147,314 − 30 = 147,284 ✓

## 5. Cause classification

| Possible cause | Finding |
|---|---|
| Incorrect aggregation counts | No. Aggregation (mean within station-hour) preserves obs counts correctly. |
| Incorrect report calculations | **Partially.** The cleaned-dataset totals (147,357 / 147,365 / 147,284)
  match the cleaned data exactly. However, the Phase 1 narrative figure of
  "138,451 total observations" was an arithmetic error: it resulted from
  incorrectly summing per-station raw rows. Independent recalculation from all
  12 raw PSV files gives 147,451 total raw observation slots (row counts), with
  per-variable non-null counts of 147,390 / 147,365 / 147,314. The narrative
  figure has been corrected to 147,451 throughout this document. |
| Counting same observation more than once | No. Each raw observation contributes to exactly one station-hour obs_count. |
| Incorrect variable mapping | No. Pressure correctly mapped from `altimeter` column. |
| QC screening of suspect values | **Yes.** 33 temperature + 30 pressure values screened to NaN and recorded in qc_summary.csv. |

## 6. Verification checks performed

- All 12 station IDs correctly mapped from GHCNh station list. ✓
- All timestamps in UTC (ISO 8601, `YYYY-MM-DDTHH:MM:SS`). ✓
- Pressure consistently identified as `altimeter` (sea-level-reduced pressure, hPa/millibars), NOT `station_level_pressure` or `sea_level_pressure` (both empty for Indian GHCNh stations). ✓
- Relative humidity identified as derived where Measurement_Code = `D`; derived count retained in `rhum_derived_count`. ✓
- Missing values remain missing (NaN); no artificial observations introduced; no forward filling. ✓
- Cleaned dataset row count (81,864 station-hours) and observation counts independently reproducible from raw PSV files. ✓

## 7. Conclusion

No data was altered or fabricated. The Phase 1 totals are correct for the cleaned,
QC-screened dataset. The difference from raw PSV counts is entirely attributable to
documented QC screening, and every screened observation is accounted for in
`outputs/sna/data_quality/qc_summary.csv`. Graph construction in Phase 2 uses the
cleaned dataset, so only QC-screened (valid) observations contribute to network
analysis.
