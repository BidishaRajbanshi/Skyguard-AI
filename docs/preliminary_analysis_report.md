# Preliminary Analysis Report - SkyGuard AI

## 1. Initial descriptive statistics

See `docs/network_data_description.md` section 2 for the full table. Summary:
8,784 hourly observations, 2024, no missing values, no duplicates, no gaps.
temp mean 25.57 (std 3.92), rhum mean 72.86 (std 18.44), pres mean 1014.03
(std 3.59). temp and rhum are strongly negatively correlated (r = -0.854);
temp-pres weakly negative (r = -0.200).

## 2. Time-series plots

![Hourly series](figures/time_series_all.png)

![Daily means](figures/time_series_daily.png)

![Monthly boxplots](figures/monthly_boxplots.png)

All three sensors show clear seasonal structure: temperature and humidity
anti-correlate through the year, pressure is comparatively stable.

## 3. Feature distributions and relationships

![Distributions](figures/distributions.png)

![Relationships](figures/relationships.png)

Temperature and humidity are bounded and roughly unimodal; pressure is narrow
(std 3.59 hPa around 1014).

## 4. Missing-value, duplicate, timestamp, and interval checks

Stage 2 (`outputs/validation_report.json`): 0 missing values per column, 0
duplicate timestamps, 0 missing hourly slots out of 8,784, timestamps monotonic,
no plausibility violations. Jump flags: temp 21 h, rhum 53 h, pres 213 h
(2.4 % of hours). Flatline flags: 0.

## 5. Initial observations and unusual changes

The jump flags above are **screening candidates**, not confirmed faults. Most
pres flags likely reflect real weather fronts given the small 5 hPa/h
threshold and the 2.4 % rate. No flatlines were found, so stuck-sensor events
in 2024 (if any) were shorter than 12 h or did not occur.

## 6. Interpretation of the initial screening results

The rule thresholds were chosen so screening stays informative (21/53/213
flags per year) rather than drowning in noise. Severity is defined as impact on
data usability, not probability of sensor failure. A flag means "review this
hour", not "this sensor is broken".

## 7. Early findings and limitations

- Single station, single year, three fields; `pres` meaning unconfirmed.
- No labelled faults, so screening precision cannot be measured on real data.
- Jump thresholds are engineering choices; changing them changes flag counts.
- Graph-network metrics (degree distribution, centrality, community detection,
  resilience) are **not applicable** to this single-station three-variable
  time series and were not computed. See `docs/rubric_scope_gap.md`.
