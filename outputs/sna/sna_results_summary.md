# SKYGUARD AI SNA Extension - Results Summary (Phase 2)

**Measured results are stated first; interpretation follows. All figures under
`outputs/sna/`. No existing SkyGuard AI file was modified.**

## Measured results

### Datasets

Raw GHCNh station-year PSV files: 12 (South India), **147,451 total raw
observation slots** (sum of row counts across all 12 station-year files;
2024 is a leap year so stations reporting every hour contribute 8,784 rows,
stations reporting at :30 offsets contribute fewer). Per-variable non-null
counts after QC screening: temperature 147,357; relative humidity 147,365;
pressure (altimeter hPa) 147,284. Raw per-variable non-null counts before QC:
temperature 147,390; relative humidity 147,365; pressure 147,314. The
difference (33 temperature + 30 pressure values) is attributable to QC
screening (plausibility range + quality-code screening), documented in
`outputs/sna/data_quality/corrected_qc_summary.md`. Per-variable counts cannot
be summed across variables because each observation row carries all three
variables.

Cleaned multi-station hourly dataset: 81,864 station-hours, 12 stations,
2024-01-01 to 2024-12-31 (UTC).

### Graph Model A - Geographic k-NN (k=4)

- Nodes: 12; Edges: 32; Density: 0.485; Components: 1 (connected).
- Avg clustering: 0.707; Avg shortest path length: 1.61 hops.
- Top degree centrality: Bangalore 0.727, Salem 0.727, Calicut 0.636.
- Top betweenness: Salem 0.255, Bangalore 0.150, Calicut 0.135.

### Graph Model B - Temperature correlation (|r| > 0.5, min overlap 720h)

- Nodes: 12; Edges: 63; Density: 0.955; Components: 1 (connected).
- Avg clustering: 0.960; Avg shortest path length: 1.05 hops.
- Degree centrality = 1.000 for 8 of 12 stations (not all 12).

### Sensitivity (threshold)

- |r| > 0.3: 66 edges; |r| > 0.5: 63 edges; |r| > 0.7: 21 edges.

### Community detection (greedy modularity, correlation network)

- Communities: 1 (all 12 stations in one community).

### Bipartite station-variable graph

- Nodes: 15 (12 stations + 3 variables); Edges: 36 (complete unweighted).
- Every station observes all 3 variables (station degree 3; variable degree 12).
- Station projection: K12 (66 edges); Variable projection: K3 (3 edges).
- Because the unweighted graph is complete, the unweighted projections have no
  discriminatory power. Weighted summaries (observation-count and coverage-fraction
  edge weights) are provided in
  `outputs/sna/bipartite/weighted_station_summary.csv` and
  `weighted_variable_summary.csv` to discriminate stations by data availability.

### Graph isomorphism (quarterly snapshots)

- Q1 (Jan-Mar): 65 edges; Q2 (Apr-Jun): 59; Q3 (Jul-Sep): 47; Q4 (Oct-Dec): 49.
- No pair exactly isomorphic (GraphMatcher: False for all 6 pairs).
- Jaccard edge-set similarity: 0.655–0.908 across pairs.
- Graph edit distance (GED): exact results for 4 of 6 pairs
  (Q1-Q2: 6; Q1-Q3: 18; Q1-Q4: 16; Q2-Q3: 12). Two pairs (Q2-Q4, Q3-Q4) timed
  out after 30 s per subprocess call and are recorded as None; GED is
  exponential in the worst case and not consistently feasible for these dense
  12-node graphs. Jaccard similarity and edge-difference measures are retained
  as complementary structural comparisons for all pairs. Jaccard is NOT GED.
- Q3 (monsoon) has fewest edges (47).

### Quarterly overlap (minimum 720 station-hours)

- Q1: 1 of 66 station pairs below threshold; Q2: 1 of 66; Q3: 3 of 66;
  Q4: 11 of 66. The 720-hour minimum overlap requirement is meaningful for
  three-month snapshots and excludes sparser station pairs, especially in Q4.
- Full-year: 0 of 66 pairs below threshold (minimum overlap 2,243 hours).

### Network resilience (5 seeded random trials averaged; targeted removal
recalculated after each step; seed 42)

- Largest-component fraction of original 12 nodes after 5 removals:
  - Geographic: random 0.5167; targeted degree 0.5833; targeted betweenness 0.5833.
  - Correlation: random 0.5833; targeted degree 0.5833; targeted betweenness 0.5833.
- Largest-component fraction of remaining nodes after 5 removals:
  - Geographic: random 0.8857; targeted degree 1.0000; targeted betweenness 1.0000.
  - Correlation: all scenarios 1.0000.
- The two fractions differ because the denominator changes (original 12 vs.
  remaining nodes). Correlation graph stays connected (fraction of remaining =
  1.0) due to high density.

## Interpretation (not measurement)

- Geographic proximity models physical topology only; it does not imply
  weather similarity.
- High centrality != meteorological importance; it reflects network position.
- All stations in one community indicates strong temperature-anomaly
  co-variation across South India at |r| > 0.5; the threshold is too dense to
  resolve finer geographic sub-communities. This is a limitation of the
  current network's resolution, not proof that every station behaves identically.
- Complete bipartite coverage means no station is uniquely "complete"; every
  station measures temp, rhum and pressure. Weighted summaries show relative
  differences in observation volume and coverage.
- Quarterly snapshots are structurally similar but not identical (Jaccard
  0.66–0.91); Q3 monsoon shows the weakest anomaly correlation (47 edges).
- Resilience results are a small-network simulation, not real-world station
  reliability evidence. Do not interpret simulated station removal as a
  real-world failure experiment.
- A dense correlation graph is not automatically a highly reliable weather
  network; density reflects threshold choice (|r| > 0.5) and shared seasonality
  removed by anomaly computation.

## Files produced

All under `outputs/sna/` (graphs as GraphML, tables as CSV, figures as PNG)
plus `docs/sna_graph_analysis.md` and `src/sna/` modules.

## Integrity

- `data/skyguard_cleaned_data.csv` SHA-256 unchanged:
  `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`.
- Existing tests: 281 passed (no regressions).
