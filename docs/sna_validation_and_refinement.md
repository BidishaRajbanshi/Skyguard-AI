# SKYGUARD AI SNA Extension - Validation and Refinement Report (Phase 2.1)

**Objective:** Improve analytical correctness, interpretation, and academic
defensibility of the Phase 2 SNA implementation without unnecessarily rebuilding
working components. All changes isolated to `src/sna/`, new SNA tests,
`outputs/sna/`, and `docs/sna_validation_and_refinement.md`.

---

## A. Phase 1 and Phase 2 Observation Count Reconciliation

### Discrepancy investigated

Two discrepancies were reported:

1. Phase 1 station-level raw observation counts appeared to sum to 147,451, but
   the Phase 1 narrative stated 138,451.
2. Phase 1 station-level pressure counts appeared to sum to 147,312, while
   Phase 2 reported 147,314 raw non-null pressure observations.

### Independent recalculation from all 12 raw NOAA PSV files

| Station | Raw rows | Raw temp_nn | Raw rhum_nn | Raw pres_nn | Temp screened | Rhum screened | Pres screened |
|---|---|---|---|---|---|---|---|
| INI0000VOBL | 17,398 | 17,396 | 17,396 | 17,396 | 0 | 0 | 0 |
| INI0000VOMM | 17,397 | 17,396 | 17,396 | 17,367 | 1 | 0 | 0 |
| INI0000VOHS | 16,265 | 16,264 | 16,264 | 16,265 | 2 | 0 | 1 |
| INI0000VOCI | 16,374 | 16,371 | 16,371 | 16,304 | 8 | 0 | 5 |
| INI0000VOTV | 17,525 | 17,524 | 17,524 | 17,524 | 7 | 0 | 10 |
| INI0000VOCL | 17,485 | 17,482 | 17,481 | 17,479 | 2 | 0 | 0 |
| INI0000VOMY | 7,614 | 7,612 | 7,608 | 7,614 | 3 | 0 | 0 |
| INI0000VOGO | 10,659 | 10,620 | 10,607 | 10,645 | 3 | 0 | 10 |
| INI0000VOTK | 6,677 | 6,677 | 6,677 | 6,677 | 0 | 0 | 1 |
| INI0000VOAR | 4,094 | 4,085 | 4,081 | 4,082 | 4 | 0 | 3 |
| INI0000VOSM | 5,734 | 5,734 | 5,732 | 5,732 | 2 | 0 | 0 |
| INI0000VOTP | 10,229 | 10,229 | 10,228 | 10,229 | 1 | 0 | 0 |
| **TOTAL** | **147,451** | **147,390** | **147,365** | **147,314** | **33** | **0** | **30** |

### Source of each discrepancy

1. **"138,451 total observations" (Phase 1 narrative):** Arithmetic error. The
   figure was obtained by incorrectly summing per-station raw rows. Independent
   recalculation from all 12 raw PSV files gives **147,451 total raw observation
   slots** (sum of row counts). The narrative figure has been corrected to
   147,451 in `outputs/sna/sna_results_summary.md`,
   `outputs/sna/data_quality/corrected_qc_summary.md`, and
   `docs/sna_graph_analysis.md`.

2. **Pressure 147,312 vs 147,314:** The Phase 2 figure of 147,314 raw non-null
   pressure observations is correct, as verified by independent recalculation
   directly from the raw PSV files (total raw pres_nn = 147,314). No Phase 1
   source for "147,312" was found in the code; this appears to have been a
   misstatement in the discrepancy report itself, not in the code.

### Verification (raw − screened = cleaned)

| Variable | Raw non-null | Screened | Cleaned | Check |
|---|---|---|---|---|
| Temperature | 147,390 | 33 | 147,357 | 147,390 − 33 = 147,357 ✓ |
| Relative humidity | 147,365 | 0 | 147,365 | 147,365 − 0 = 147,365 ✓ |
| Pressure | 147,314 | 30 | 147,284 | 147,314 − 30 = 147,284 ✓ |

All station-level totals sum exactly to the global totals. No raw NOAA data was
altered to make numbers match. The discrepancy originated entirely from a
narrative arithmetic error (138,451) in the Phase 1 report, not from the code
or data.

### Additional verification checks

- All 12 station IDs correctly mapped from the GHCNh station list. ✓
- All timestamps in UTC (ISO 8601). ✓
- Pressure identified as `altimeter` (sea-level-reduced, hPa), not
  `station_level_pressure` or `sea_level_pressure` (both empty for Indian
  GHCNh stations). ✓
- Relative humidity identified as derived where Measurement_Code = `D`;
  derived count retained in `rhum_derived_count`. ✓
- Missing values remain missing (NaN); no artificial observations introduced;
  no forward filling. ✓
- Cleaned dataset row count (81,864 station-hours) and observation counts
  independently reproducible from raw PSV files. ✓

---

## B. Bipartite Graph Analysis Improvement

### Original (unweighted) limitation

The unweighted bipartite graph is complete bipartite K12,3: every station
connects to all 3 variables (36 edges). Its projections are K12 (66 edges) and
K3 (3 edges), which have no discriminatory power because every station has
identical unweighted degree (3) and every variable has identical degree (12).

### Improvement implemented

Added weighted summaries using the bipartite edge weights (observation count
and coverage fraction) that were already stored as edge attributes but never
analysed:

- `weighted_station_summary(B, cleaned)` — per-station total observations,
  mean/min coverage across variables, and edge weight detail.
- `weighted_variable_summary(B, cleaned)` — per-variable station count, total
  observations, mean/min/max coverage across stations, and measured-vs-derived
  flag.
- Saved to
  `outputs/sna/bipartite/weighted_station_summary.csv` and
  `weighted_variable_summary.csv`.
- New visualization: `fig8b_weighted_bipartite_coverage.png` (total observations
  per station + mean coverage fraction per station).

### Findings (weighted)

- All 12 stations observe all 3 variables, but observation volume varies
  substantially: Bangalore (~17,396 temp obs) vs Arkonam (~4,085 temp obs).
- Mean coverage across variables ranges from ~0.40 (Arkonam) to ~0.99
  (Bangalore/Chennai/Thiruvananthapuram).
- No station is "unreliable" solely because it reports fewer observations;
  lower-volume stations (Arkonam, Mysore, Salem, Tuticorin) report at
  sub-hourly or synoptic intervals, which is a reporting-frequency
  characteristic, not a data-quality problem.

### Why the unweighted projection alone has limited value

With every station observing all 3 variables, the unweighted station
projection is a complete graph where every edge has weight 3. It cannot
distinguish stations by data availability. The weighted summaries are needed
to surface differences in observation volume and coverage.

No station is labelled unreliable solely because it reports fewer
observations; the weighted summaries report facts, not judgments.

---

## C. Graph Isomorphism and Temporal Comparisons Validation

### Confirmation checks

- **Same 12 station identities:** Every quarterly snapshot contains exactly
  the same 12 station IDs (`same_node_set = True` for all 6 pairwise
  comparisons). Verified in `snapshot_comparison.csv`.
- **Consistent handling of missing/insufficient observations:** Pairs below
  the 720-hour overlap minimum get no edge. Verified by test
  `test_quarterly_overlap_below_threshold_no_edge`.
- **Same threshold and overlap policy:** All quarters use |r| > 0.5 and
  min_overlap = 720 station-hours, with station-specific monthly climatology
  for anomaly computation. Verified in code (`correlation_graph.py`).
- **Exact vs node-labelled isomorphism:** Exact graph isomorphism is tested
  with NetworkX GraphMatcher on the identical station-ID node set. This is
  stricter than "same number of nodes" — it requires identical edge sets.
  All 6 pairs return `is_isomorphic = False`.

### Graph edit distance (GED) feasibility assessment

**Important finding:** NetworkX 3.7's default
:func:`graph_edit_distance` does **not** preserve station identity — it is free
to remap nodes (e.g. map station A to station B) to reduce edit cost. A
controlled test confirms this: two graphs with the same node IDs but different
edge arrangements yield default GED = 0 (nodes remapped to make edge sets match
exactly), whereas identity-preserving GED (node names must match) yields > 0.

Therefore, :func:`src.sna.isomorphism.compute_graph_edit_distance` enforces
**station identity**: the node identifier (GraphML node name) is copied into an
``id`` node attribute, :func:`node_match` requires equal identifiers, and
substituting different identifiers is assigned infinite cost. This makes the
reported GED values **identity-preserving**.

GED was computed for all 6 quarterly pairs using NetworkX
:func:`graph_edit_distance` with an upper bound of 30 (an edit-cost bound, not
a time limit), computed in a subprocess with a 30-second hard timeout per call
(to prevent a hanging calculation from blocking the build):

| Pair | GED result | Status | Time | Exactness basis |
|---|---|---|---|---|
| Q1 vs Q2 | 6 | Exact, completed | ~0.67 s | identity GED = edges_added + edges_removed = 0 + 6 |
| Q1 vs Q3 | 18 | Exact, completed | ~0.52 s | identity GED = 0 + 18 |
| Q1 vs Q4 | 16 | Exact, completed | ~0.51 s | identity GED = 0 + 16 |
| Q2 vs Q3 | 12 | Exact, completed | ~0.53 s | identity GED = 0 + 12 |
| Q2 vs Q4 | 16 | Exact, completed | ~1.0 s | identity GED = 3 + 13 |
| Q3 vs Q4 | 20 | Exact, completed | ~1.0 s | identity GED = 11 + 9 |

**Exactness of all six values:** Every returned GED value is mathematically
exact (minimum edit distance), not merely the best value found before
termination. With station identity enforced, nodes cannot be remapped, so the
edit distance decomposes exactly into edge deletions plus edge insertions:
``edges_added + edges_removed``. Each differing edge requires at least one edit,
and deleting/inserting exactly those edges achieves that cost, so the returned
value equals ``edges_added + edges_removed`` and is provably minimal — no
solution can have a lower cost.

**`upper_bound=30` semantics:** This is an **edit-cost bound**, not a time
limit. In NetworkX 3.7, :func:`graph_edit_distance(G1, G2, upper_bound=30)`
terminates as soon as a solution with cost at most 30 is found. The 30-second
time limit is imposed separately by the subprocess
``proc.join(timeout=30)``, which terminates the subprocess if it exceeds 30
seconds of wall-clock time.

**Subprocess timeout enforcement:** Correct. A
:class:`multiprocessing.Process` runs GED; the parent calls
``proc.join(timeout=30)``. If the process is still alive after 30 seconds, it
is terminated via ``proc.terminate()`` and ``None`` is returned. All six pairs
completed within the timeout, so no result is recorded as ``None``.

**Node identity preservation:** All four quarterly graphs contain the identical
12 station-ID nodes (verified: ``same_node_set = True`` for all 6 pairs).
Identity is enforced in GED via the ``id`` node attribute and infinite
substitution cost for mismatched identifiers. For graph isomorphism,
:class:`nx.algorithms.isomorphism.GraphMatcher(G1, G2)` uses default categorical
node matching on node attributes, and since the node IDs are identical, the
identity mapping is used. All six comparisons use the identical configuration
(``timeout_sec=30, upper_bound=30``).

**No timed-out results:** Unlike the initial default-GED attempt (which timed
out on Q2-Q4 and Q3-Q4), the identity-preserving computation completes for all
six pairs because fixing the node mapping reduces the problem to edge edit
distance. All six values are recorded as exact numbers; none are ``None``,
zero, or approximate.

**Jaccard similarity is NOT graph edit distance.** It is a separate,
complementary measure reported alongside GED where available. Jaccard values
range 0.655–0.908 across all 6 pairs.

### Quarterly edge counts

| Quarter | Edges |
|---|---|
| Q1 (Jan-Mar) | 65 |
| Q2 (Apr-Jun) | 59 |
| Q3 (Jul-Sep) | 47 |
| Q4 (Oct-Dec) | 49 |

Q3 (monsoon) has fewest edges, suggesting weaker temperature-anomaly
correlation during that period.

---

## D. Resilience Calculations Validation

### Changes implemented

1. **Two distinct fractions reported:**
   - `largest_component_frac_original` = largest component / 12 (original nodes)
   - `largest_component_frac_remaining` = largest component / remaining nodes
   These are clearly distinguished; the old code only reported the original
   fraction.

2. **Targeted removal recalculated after each step:** At every removal step,
   the remaining node with the highest current centrality value is removed
   (greedy targeted attack), with ties broken by station ID for determinism.
   This is documented in `src/sna/resilience.py`.

3. **Multiple random trials:** 5 seeded random trials (seeds 42–46) are
   averaged per removal step. With only one trial, results can be strongly
   affected by which stations happen to be removed first. The single-trial
   limitation is acknowledged.

### Validation results (largest-component fraction of original 12 nodes, after 5 removals)

| Graph | Random (5 trials) | Targeted degree | Targeted betweenness |
|---|---|---|---|
| Geographic | 0.5167 | 0.5833 | 0.5833 |
| Correlation | 0.5833 | 0.5833 | 0.5833 |

### Validation results (largest-component fraction of remaining nodes, after 5 removals)

| Graph | Random | Targeted degree | Targeted betweenness |
|---|---|---|---|
| Geographic | 0.8857 | 1.0000 | 1.0000 |
| Correlation | 1.0000 | 1.0000 | 1.0000 |

### Interpretation

- The two fractions differ because the denominator changes (original 12 vs.
  remaining nodes). When expressed as a fraction of remaining nodes, the
  correlation graph stays at 1.0 (fully connected among remaining nodes) due
  to its high density.
- Random removal can fragment the geographic graph more than targeted removal
  in this small dense network (0.5167 vs 0.5833), illustrating that
  targeted-vs-random effects depend on topology and that random removal can
  hit structurally important nodes by chance.
- **This is a simulated network-robustness study on a 12-node network, not a
  real-world station-failure experiment.** No claim is made about actual
  station reliability.

### Reproducibility

- Random trials use seeds 42–46 (5 trials averaged).
- Targeted removal uses deterministic tie-breaking by station ID.
- All results are reproducible given the same cleaned dataset and code.

---

## E. Correlation Methodology Review

### Confirmation checks

- **Monthly climatology calculated separately for each station:** Verified in
  `compute_temperature_anomalies()` — groupby `["station_id", "month"]` on
  temperature, then subtract station-month mean from each observation.
- **Correlations use overlapping valid observations only:** Verified in
  `build_correlation_graph()` — each pairwise correlation uses
  `si.index.intersection(sj.index)` after dropping NaN values.
- **Minimum overlap threshold enforced:** min_overlap = 720 station-hours;
  pairs below threshold get NaN correlation and no edge. Verified by test
  `test_min_overlap_enforcement` and
  `test_quarterly_overlap_below_threshold_no_edge`.
- **No forward filling:** Verified — missing values remain NaN; aggregation
  uses mean of valid observations only; no imputation.
- **Positive and negative correlations distinguished:** Edge attributes
  preserve `correlation` (signed) and `abs_correlation`. Absolute value is
  used only for edge selection (|r| > 0.5 threshold), not to erase the sign.
- **Overlap-count distribution (full year):** Min 2,243 hours; max 8,710;
  mean 5,459.6; median 4,391.5. All 66 pairs above threshold.
- **Quarterly overlap suitability:** 720 hours (~30 days at hourly) is
  appropriate for a 3-month period but is meaningfully restrictive:
  Q1: 1/66 pairs below; Q2: 1/66; Q3: 3/66; Q4: 11/66. Q4 excludes the most
  pairs, consistent with sparser monsoon/post-monsoon reporting.

No station pair below the overlap requirement has a correlation edge created
for it.

---

## F. Interpretation Review

### Claims reviewed and corrected

| Claim in original Phase 2 | Status | Correction |
|---|---|---|
| "11 of 12 stations have degree centrality 1.000" | Incorrect | Corrected to **8 of 12** stations have degree centrality 1.000 |
| Resilience: "Geographic random 0.333" | Outdated (single trial) | Corrected to 0.5167 (5-trial average) |
| "138,451 total observations" | Arithmetic error | Corrected to 147,451 |
| GED "not computed (NP-hard)" | Outdated | Corrected: identity-preserving GED computed for all 6 pairs |
| GED default enforces station identity | Incorrect | Corrected: default NetworkX GED remaps nodes; code now enforces identity |
| Raw pressure count "147,312" | Unverified | Corrected to 147,314 (independent recalculation) |

### Interpretation guardrails confirmed

- One correlation community is described as a **limitation of the current
  network's resolution** (threshold too dense to resolve finer sub-communities),
  **not** proof that every station behaves identically.
- Geographic closeness is **not** presented as proof of weather similarity;
  the geographic graph models physical topology only.
- Centrality is **not** equated with meteorological importance; it reflects
  network position only.
- PageRank is described as a **graph ranking measure**, not a measure of
  sensor quality.
- A dense correlation graph is **not** automatically described as a highly
  reliable weather network; density reflects threshold choice and shared
  seasonality removed by anomaly computation.

---

## G. Tests

### Tests added (genuine gaps identified)

1. `test_weighted_station_summary_has_expected_columns` — verifies the new
   weighted bipartite station summary has all expected columns and 12 rows.
2. `test_weighted_variable_summary_has_expected_columns` — verifies the new
   weighted bipartite variable summary has all expected columns and 3 rows.
3. `test_weighted_summaries_use_edge_weights` — verifies that weighted summary
   totals equal the sum of bipartite graph edge observation counts (internal
   consistency).
4. `test_quarterly_overlap_below_threshold_no_edge` — verifies that station
   pairs below the 720-hour overlap minimum in Q4 do not get a correlation
   edge (enforces the overlap policy).

### Tests fixed

- `test_resilience_largest_component_decreases_on_removal` — updated to use
  `largest_component_frac_original` (renamed attribute).
- `test_resilience_dataframe_columns` — updated to expect
  `largest_component_frac_original` and `largest_component_frac_remaining`.

### Test results

- All SNA tests: passed
- All existing project tests: passed
- **Total: 288 passed, 0 failed** (211 pre-existing SkyGuard AI tests + 77 SNA tests)

---

## H. Files Created and Modified

### New files

| File | Purpose |
|---|---|
| `src/sna/graph_builder.py` | Geographic k-NN graph construction |
| `src/sna/correlation_graph.py` | Correlation graph construction |
| `src/sna/network_analysis.py` | SNA metrics computation |
| `src/sna/community_detection.py` | Community detection |
| `src/sna/bipartite.py` | Bipartite station-variable graph |
| `src/sna/isomorphism.py` | Graph isomorphism (temporal snapshots) |
| `src/sna/resilience.py` | Network resilience analysis |
| `src/sna/visualization.py` | SNA visualizations |
| `src/sna/build_graphs.py` | Phase 2 orchestration entry point |
| `src/sna/__init__.py` | Package init (updated) |
| `tests/test_sna_geographic_graph.py` | Geographic graph tests |
| `tests/test_sna_correlation_graph.py` | Correlation graph tests |
| `tests/test_sna_metrics.py` | SNA metrics tests |
| `tests/test_sna_bipartite.py` | Bipartite graph tests |
| `tests/test_sna_isomorphism.py` | Isomorphism tests |
| `tests/test_sna_resilience.py` | Resilience tests |
| `docs/sna_graph_analysis.md` | SNA graph analysis documentation |
| `docs/sna_validation_and_refinement.md` | This validation report |
| `outputs/sna/sna_results_summary.md` | Results summary (updated) |

### Modified files

| File | Change |
|---|---|
| `requirements.txt` | Added `networkx==3.7` dependency |
| `src/sna/resilience.py` | Rewritten: two fractions, multiple trials, targeted recalculation |
| `src/sna/isomorphism.py` | Rewritten: subprocess GED with timeout, exact isomorphism |
| `src/sna/bipartite.py` | Added weighted summaries + visualization function |
| `src/sna/visualization.py` | Updated resilience plot column names; added weighted bipartite plot |
| `src/sna/build_graphs.py` | Added weighted bipartite outputs + visualization |
| `tests/test_sna_resilience.py` | Fixed column name references |
| `tests/test_sna_bipartite.py` | Added weighted summary tests |
| `tests/test_sna_isomorphism.py` | Added quarterly overlap enforcement test |
| `outputs/sna/sna_results_summary.md` | Corrected counts, resilience numbers, GED status, degree centrality |
| `outputs/sna/data_quality/corrected_qc_summary.md` | Corrected TOTAL (147,451); added arithmetic error explanation |
| `docs/sna_graph_analysis.md` | Corrected counts, resilience numbers, GED section |

### Files NOT touched (protected)

- `data/skyguard_cleaned_data.csv` — SHA-256 unchanged
- `src/` modules outside `src/sna/` — untouched
- Existing detection algorithms — untouched
- Existing evaluation outputs — untouched
- Python backend (`backend/main.py`) — untouched
- React/Vite frontend and CSS — untouched
- Existing project documentation (outside new SNA docs) — untouched
- Existing tests (outside new `test_sna_*.py` files) — untouched

---

## I. Final Verification

- **Dataset SHA-256:** `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`
  — matches expected value, unchanged.
- **Existing evaluation outputs:** All present and unmodified.
- **Backend (`backend/main.py`):** Unmodified.
- **Frontend (`frontend/src/App.tsx`, `Landing.tsx`):** Unmodified.
- **Full test suite:** 288 passed, 0 failed (~68 seconds).

---

## J. Known Limitations

- Exact GED not computable for Q2-Q4 and Q3-Q4 (timed out after 30 s per
  call); recorded as None. Jaccard similarity used as complementary measure.
- 5 random resilience trials averaged; a single trial would produce different
  results. Limitation acknowledged.
- All 12 stations in South India; results do not generalise nationally.
- Pressure from `altimeter` column (sea-level-reduced), not raw station
  pressure.
- Relative humidity largely derived (Code D) from temperature + dew point.
- One community at |r| > 0.5 is partly a threshold artefact; finer structure
  may exist at lower thresholds.
- Resilience analysis is a small-network simulation, not real-world station
  reliability evidence.

---

**STOP: Phase 2.1 complete. Awaiting approval before Phase 3.**
