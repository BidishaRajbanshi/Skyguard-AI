# Final Analytical Report - SkyGuard AI

## Abstract

SkyGuard AI screens hourly temperature, relative-humidity, and pressure-related
observations from an automatic weather station for unusual behaviour. A
transparent rule-based quality-control detector and an unsupervised Isolation
Forest are compared. Because no labelled real faults exist, controlled
synthetic faults are injected into a held-out test period and both detectors
are evaluated against the known labels. On the 4,413 held-out rows (Jul-Dec
2024) the rule-based detector reaches row-level precision 0.197 / recall 0.245
/ F1 0.218 with FPR 0.0218, while the Isolation Forest reaches 0.200 / 0.011
/ 0.020 with FPR 0.0009. The gap rule detects all 3 communication gaps.
These are controlled-test results, not real-world AWS accuracy.

## 1. Introduction and problem definition

AWS sensors can fail silently (spikes, drift, flatlines, missing blocks,
communication gaps). Without labelled failures, a detector's real accuracy is
unknown. The project's goal is a defensible screening workflow plus an honest
evaluation on synthetic faults, with every limitation stated.

## 2. Objectives and scope

See `docs/project_proposal.md`. Scope: one station, one year (2024), three
fields, offline analysis, no real-time ingestion, no claim of operational
accuracy.

## 3. Related work

No external literature is cited because no sources were verified within this
repository. The methods used (rule-based QC, Isolation Forest) are standard;
any citation would be unverified and is deliberately omitted.

## 4. Dataset and preprocessing

See `docs/network_data_description.md`. 8,784 hourly rows, 2024, no
missing/duplicate/gap. Stage 2 validates without deleting rows. `pres`
units/provenance UNCONFIRMED.

## 5. System architecture

Modules in `src/`: `data_loader`, `data_validation`, `rule_based_detector`,
`anomaly_injection`, `preprocessing`, `isolation_forest_detector`,
`evaluation`, `reporting`, `dashboard`. Entry points `python -m src.*` and
`app.py`. Thresholds centralised in `src/config.py`.

## 6. Detection algorithms

- **Rule-based (`src/rule_based_detector.py`)**: plausibility limits, sudden
  change (jump) thresholds temp 5 / rhum 20 / pres 5, flatline >= 12 h,
  missing measurement, invalid timestamp. Flags are screening hits.
- **Isolation Forest (`src/isolation_forest_detector.py`)**: scikit-learn
  IsolationForest, 200 trees, contamination 0.01, random_state 42, features
  temp/rhum/pres only. Preprocessing (median imputation + standardisation) is
  fit on training data only. Trained on pristine Jan-Jun 2024 (4,368 rows).

## 7. Synthetic fault-generation methodology

Stage 4 injects 26 events (seed 42): 5 spike_up, 5 spike_down, 3 drift,
4 flatline, 4 noise, 3 missing_block, 2 communication_gap. 130 cells modified,
6 observations removed, 136 rows affected, 155 label rows, 98.45 % clean.
Labels are (timestamp, variable, fault_type, event) with `value_modified`,
`observation_removed`, `combined_row_anomaly`. Labels are evaluation-only.

## 8. Experimental setup and chronological split

Train: 2024-01-01 to 2024-06-30 (4,368 rows, pristine). Test: 2024-07-01
to 2024-12-31 (4,416 rows). Split rule `time <= train_end`. Both detectors
score the same held-out synthetic slice; the saved Stage 5 model is reused
(no retraining, no label use). Ground truth is consulted only after
predictions exist.

## 9. Evaluation definitions and metrics

- Row level: universe = timestamps present in the held-out slice (4,413);
  actual positive = timestamp with >=1 fault-window label.
- Cell level: universe = present timestamp x {temp, rhum, pres} (13,239);
  actual positive = labelled cell still present. Overlapping labels on one
  cell count once.
- Missingness level: universe = all 4,416 expected hourly slots; actual
  positive = removed timestamp; predicted = reported missing timestamp.
- TP/FP/FN/TN as usual. Precision = TP/(TP+FP) (0 if no alarms), Recall =
  TP/(TP+FN) (0 if no actuals), F1 harmonic, Specificity = TN/(TN+FP),
  FPR = FP/(FP+TN) (denominator = actual negatives). Communication gaps are
  judged separately because those rows do not exist.

## 10. Results

Overall (from `outputs/evaluation/overall_metrics.csv`):

| detector | level | TP | FP | FN | TN | P | R | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|
| rule_based | row | 23 | 94 | 71 | 4225 | 0.197 | 0.245 | 0.218 | 0.0218 |
| rule_based | cell | 22 | 98 | 72 | 13047 | 0.183 | 0.234 | 0.206 | 0.0075 |
| rule_based | missing | 3 | 0 | 0 | 4413 | 1.000 | 1.000 | 1.000 | 0.0000 |
| isolation_forest | row | 1 | 4 | 93 | 4315 | 0.200 | 0.011 | 0.020 | 0.0009 |
| isolation_forest | cell | 1 | 14 | 93 | 13131 | 0.067 | 0.011 | 0.018 | 0.0011 |
| isolation_forest | missing | 0 | 0 | 3 | 4413 | 0.000 | 0.000 | 0.000 | 0.0000 |

Per-fault-type row-level recall (from `outputs/evaluation/per_fault_type_metrics.csv`):

| fault type | n (test) | rule recall | IF recall |
|---|---|---|---|
| spike_up | 1 | 1.00 | 0.00 |
| spike_down | 5 | 1.00 | 0.20 |
| missing_block | 13 | 1.00 | 0.00 |
| drift | 41 | 0.10 | 0.00 |
| flatline | 19 | 0.00 | 0.00 |
| noise | 15 | 0.00 | 0.00 |
| communication_gap | 3 | 1.00 (gap rule) | 0.00 (by design) |

Detection delay: rule-based 11/17 events detected, mean 1.36 h; IF 1/17, mean 0.0 h.

## 11. Comparison of the two detectors

The rule-based detector catches sharp, single-hour faults (spikes, missing
blocks, gaps) but misses gradual drift (hourly step below the jump threshold),
noise (amplitude below threshold), and flatlines (6-9 h runs below the 12 h
threshold). The Isolation Forest flags only 5 of 4,413 rows (0.1 %) and
catches a single spike, because contamination=0.01 sets a training-period
threshold that does not transfer to the held-out distribution. The gap rule is
perfect on the 3 communication gaps because it reads the same timestamps.

## 12. Discussion and interpretation

- Precision is low for both (~0.20) because the rule detector's natural
  weather jump flags (213 pres hours/year) dominate false positives.
- The IF's near-zero recall is an honest result of threshold transfer, not a
  bug.
- Synthetic magnitudes (10-25 unit spikes) are larger than many real faults,
  so these numbers are an upper bound on real-world usefulness.
- `spike_up` has n=1 in the test period; its 1.00 recall is not conclusive.

## 13. Limitations and threats to validity

- Synthetic faults approximate selected scenarios only.
- Small per-type samples (spike_up n=1, spike_down n=5).
- Pressure provenance/units unconfirmed.
- Chronological split removes temporal leakage but not seasonal drift.
- No real labelled AWS faults, so operational accuracy is not established.
- contamination is an assumption, not a measured fault rate.

## 14. Conclusion and future work

The project delivers a complete, tested, honest screening workflow with
auditable outputs and a dashboard. Future work: real labelled faults, per-station
threshold tuning, longer flatline handling, and (only if the instructor
requires it) a graph-network extension - see `docs/rubric_scope_gap.md`.

## 15. References

None. No sources were verified in this repository, so none are cited. Methods
(Isolation Forest, rule-based QC) are standard and described in the code.
