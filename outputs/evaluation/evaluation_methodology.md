# SkyGuard AI - Stage 6 Evaluation Methodology

## Evaluation design

The Isolation Forest was trained on the **pristine** observations of 2024-01-01 to 2024-06-30 (Stage 5) and never sees the synthetic file during training. Both detectors are then run on the **same held-out rows**: the synthetic data for 2024-07-01 00:00:00 to 2024-12-31 23:00:00 (boundary: 2024-06-30 23:00:00, exclusive).

- Rule-based detector: Stage 3 rules, default thresholds from `src/config.py`, run on the held-out synthetic rows.
- Isolation Forest: the **saved Stage 5 model** scores the held-out synthetic rows with the frozen preprocessing pipeline. No retraining, no label-based selection of training observations.
- Ground truth (`outputs/synthetic/ground_truth_labels.csv`) is used **only after** both detectors produced their predictions.
- Alignment is by **timestamp + variable**, never by row number (the label `row` column refers to the full-year file and is ignored).

### Why not reuse the Stage 3/5 output files directly?

The Stage 3 anomaly CSV describes the *pristine* year and the Stage 5 predictions describe *pristine* test rows; neither file contains the injected faults, so comparing them to the labels would be misaligned. Scoring the saved artifacts on the synthetic held-out slice is the smallest change that yields a fair comparison.

## What counts as TP / FP / FN / TN

| level | universe | actual positive | predicted positive |
|---|---|---|---|
| row | timestamps present in the held-out synthetic slice | timestamp carries >=1 fault-window label | detector raises a row-level alarm |
| cell | present timestamp x {temp, rhum, pres} | labelled (time, variable) cell that still exists in the data | detector flags that variable at that timestamp |
| missing_observation | every expected hourly slot of the window | timestamp removed by a communication_gap fault | timestamp reported as missing by the gap rule |

Fault-window ground truth: an hour belongs to a fault event even if the injected value happens to equal the pristine value (this occurs in flatline runs). Counting only value changes would misclassify correct run-level alarms as false positives. `faulted_cells_value_modified` in the summary records how many of the faulted cells actually differ from pristine data.

Overlapping labels on one cell are de-duplicated: one cell counts as ONE actual positive, never two.

Communication gaps cannot be evaluated at row/cell level because those rows do not exist; value detectors cannot score a row that is absent. Gap detection is therefore a separate timestamp-presence problem, answered by the interval rule. The Isolation Forest has no gap concept and predicts nothing at that level (documented, not manipulated).

## Metric definitions

- **precision**: TP/(TP+FP); 0.0 when no alarms were raised
- **recall**: TP/(TP+FN); 0.0 when there are no actual positives
- **f1**: 2*precision*recall/(precision+recall); 0.0 when both are 0
- **specificity**: TN/(TN+FP); 0.0 when there are no actual negatives
- **fpr**: FP/(FP+TN) - DENOMINATOR IS ACTUAL NEGATIVES (clean rows/cells); 0.0 when there are none
- **double_counting**: overlapping labels on one cell count as ONE actual positive
- **missing_level**: communication gaps are evaluated as timestamp-presence detections, separately from value detectors

`precision` = of the alarms raised, how many were real faults.
`recall` = of the real faults, how many were caught (= detection rate).
`f1` = balance of the two; high only if both are high.
`specificity` = of the clean rows/cells, how many stayed quiet.
`fpr` = false alarms divided by all truly clean rows (denominator = TN + FP).

## Sanity check (hand-constructed example)

8 items: 3 actual positives, 5 actual negatives. Predictions give TP=2, FP=1, FN=1, TN=4.

- precision = 2/3 = 0.666667
- recall = 2/3 = 0.666667
- f1 = 2/3 = 0.666667
- specificity = 4/5 = 0.800000
- fpr = 1/5 = 0.200000

This example is asserted against the metric implementation in `tests/test_evaluation.py`, so the evaluation pipeline is checked against arithmetic done by hand.

## Results (row level)

| detector | TP | FP | FN | TN | precision | recall | f1 | fpr |
|---|---|---|---|---|---|---|---|---|
| isolation_forest | 1 | 4 | 93 | 4315 | 0.200 | 0.011 | 0.020 | 0.0009 |
| rule_based | 23 | 94 | 71 | 4225 | 0.197 | 0.245 | 0.218 | 0.0218 |

Counts: 4413 held-out rows, 94 faulted rows, 94 faulted cells, 3 removed observations.

## Honest interpretation

Three different things must not be confused:

1. **Synthetic-fault detection performance** - what this stage measures. Faults were injected with chosen magnitudes; real AWS degradations are rarely so clean.
2. **Screening of historical observations** - flagging rows in the pristine file whose ground truth is unknown. The Stage 3 outputs are of this kind: flags are leads for review, not verified errors.
3. **Operational performance on real AWS data** - NOT established by this project. No real labelled AWS faults were available, so no claim of operational accuracy is made.

Why contamination=0.01 does not guarantee 1% flagged on the holdout: contamination sets the decision threshold: scikit-learn assumes this fraction of TRAINING rows are anomalies. It is an assumption we choose, NOT a measured fault rate - real AWS fault prevalence is unknown. It affects which scores count as anomalies, not the anomaly scores themselves. The threshold is derived from training-period scores; the held-out period has its own score distribution, so the flagged share differs.

## Limitations

- Synthetic faults approximate selected scenarios; these metrics do not establish operational performance on real AWS data.
- Injected magnitudes (e.g. 10-25 unit spikes vs jump thresholds 5/20/5) make some faults easier than real sensor failures.
- pres provenance/units remain UNCONFIRMED; pressure-based flags are screening hits only.
- contamination=0.01 sets the training-period threshold - it does not guarantee 1% of held-out rows are flagged, because test-period scores follow a different distribution.
- Per-type samples with n<20 (spike_up, spike_down, ...) are not statistically conclusive.

## Reproducibility

- Input SHA-256 checksums are recorded in `evaluation_summary.json`.
- Injection seed: 42.
- Isolation Forest parameters: {'random_state': 42, 'n_estimators': 200, 'contamination': 0.01, 'features': ['temp', 'rhum', 'pres']}.
- Rule thresholds: {'rule_jump_thresholds': {'temp': 5.0, 'rhum': 20.0, 'pres': 5.0}, 'rule_plausibility_limits': {'temp': [-40.0, 55.0], 'rhum': [0.0, 100.0], 'pres': [870.0, 1085.0]}, 'flatline_min_hours': 12, 'flatline_tolerance': 0.0, 'iforest_contamination_note': 'contamination sets the decision threshold: scikit-learn assumes this fraction of TRAINING rows are anomalies. It is an assumption we choose, NOT a measured fault rate - real AWS fault prevalence is unknown. It affects which scores count as anomalies, not the anomaly scores themselves.'}.
- No randomness exists inside the evaluation itself: the same inputs always produce byte-identical outputs.

`pres` provenance and units remain **UNCONFIRMED**; pressure-based flags are screening candidates only.
