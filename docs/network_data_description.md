# Network Data Description - SkyGuard AI

The rubric heading calls this "Network Data Description"; this project's data
is a single-station hourly time series, not a graph. The description below
covers the dataset that actually exists.

## 1. Dataset source and acquisition method

The repository contains `data/skyguard_cleaned_data.csv`. No acquisition script,
API call, or provenance documentation is present in the repository, so the
original source and collection method are not verifiable from the repo. The file
is treated as the cleaned input to all downstream stages; Stage 1 inspected it
and Stage 2 validated it.

## 2. Dataset size, coverage, schema, field descriptions

- Rows: 8,784 (= 366 days x 24 h, 2024 is a leap year).
- Columns: `time`, `temp`, `rhum`, `pres`.
- Coverage: 2024-01-01 00:00:00 to 2024-12-31 23:00:00, hourly, no gaps.
- Nulls: 0 in every column. Duplicate timestamps: 0. Invalid timestamps: 0.

| Field | Meaning | Units | Provenance |
|---|---|---|---|
| time | observation timestamp | ISO-like datetime, hourly | confirmed by Stage 1 inspection |
| temp | air temperature | degrees Celsius (assumed) | no source documentation |
| rhum | relative humidity | percent (assumed; 0-100 range supports this) | no source documentation |
| pres | pressure-related field | hPa (ASSUMED, UNCONFIRMED) | UNCONFIRMED - may be derived/reanalysis, not raw station pressure |

Descriptive statistics (verified):

| field | min | max | mean | std |
|---|---|---|---|---|
| temp | 16.0 | 39.0 | 25.57 | 3.92 |
| rhum | 19.0 | 100.0 | 72.86 | 18.44 |
| pres | 1001.2 | 1024.0 | 1014.03 | 3.59 |

Correlations: temp-rhum = -0.854; temp-pres = -0.200; rhum-pres = -0.066.

## 3. Timestamp format and sampling frequency

ISO-like `YYYY-MM-DD HH:MM:SS`, hourly, monotonic, complete year, no missing
slots (Stage 2 verified 8,784 expected slots).

## 4. Preprocessing and validation

Stage 2 (`src/data_validation.py`) flags but never deletes: missing values,
duplicate timestamps, gaps, plausibility violations, sudden jumps
(temp > 5 degC/h, rhum > 20 %/h, pres > 5 hPa/h), flatlines (>= 12 h).
Result on the cleaned file: 0 missing, 0 duplicates, 0 gaps, 0 plausibility
violations, 21 temp / 53 rhum / 213 pres jump flags, 0 flatlines.

## 5. Sensor variables and known units

See the field table above. Only `temp`/`rhum` units are plausible assumptions;
`pres` is explicitly unconfirmed.

## 6. Synthetic fault generation methodology

Stage 4 (`src/anomaly_injection.py`) injects 26 events into a copy of the
cleaned data (seed 42): 5 spike_up, 5 spike_down, 3 drift, 4 flatline,
4 noise, 3 missing_block, 2 communication_gap. 130 cells modified, 6
observations removed, 136 rows affected, 155 label rows, 98.45 % clean.
Labels are per (timestamp, variable, fault_type, event); `value_modified`
marks whether the stored cell differs from pristine; `observation_removed`
marks removed rows; `combined_row_anomaly` is the row-level OR. Labels are
evaluation-only and never enter detector inputs. `allow_overlap=False`,
`min_clean_fraction=0.7`.

## 7. Data-quality assumptions

- Hourly cadence is regular by construction (verified).
- Jump flags are screening hits, not confirmed faults (weather fronts can
  produce genuine large steps).
- Flatline threshold 12 h avoids flagging the longest natural run (10 h).
- Synthetic magnitudes (10-25 units) are larger than many real faults.

## 8. Reproducibility and data limitations

- Original CSV SHA-256: `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`.
- Injection seed 42; reruns are byte-identical.
- The cleaned CSV source and acquisition method are undocumented in this repo.
- Only one station, one year, three fields; `pres` meaning unconfirmed.
- No real labelled faults, so detection performance on real AWS data is not
  established.
