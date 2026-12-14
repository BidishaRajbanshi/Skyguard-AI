# SKYGUARD AI SNA Extension - Graph Analysis Documentation

**Phase 2: Graph Construction and Social Network Analysis (SNA)**

This document describes the multi-station weather-station network analysis
module added to the SkyGuard AI project. It is a separate extension isolated
under `src/sna/`, `data/sna/`, `outputs/sna/` and `tests/`; no existing
SkyGuard AI file was modified.

---

## 1. Introduction and motivation

The existing SkyGuard AI project performs single-station anomaly detection on
temperature, relative humidity and pressure from one automatic weather station
(AWS) for 2024 (8,784 hourly observations). The project's rubric includes
social-network-analysis items (degree distribution, centrality, community
detection, resilience) that are undefined for a single station. This extension
adds a meaningful weather-station network analysis using 12 stations in South
India sourced from NOAA's Global Historical Climatology Network hourly (GHCNh).

Two complementary graph models are constructed:

- **Graph Model A (geographic):** nodes = stations, edges = geographic
  proximity (k-nearest neighbours, k=4).
- **Graph Model B (correlation):** nodes = stations, edges = similarity of
  station temperature-anomaly time series (Pearson correlation, |r| > 0.5).

A compulsory **bipartite station-variable graph** and compulsory **graph
isomorphism** and **network resilience** analyses complete the SNA.

---

## 2. Dataset and station network

### Source

NOAA NCEI Global Historical Climatology Network hourly (GHCNh), version 1.1.0.
Official product page:
https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly

Station-year files downloaded from:
`.../hourly/access/by-year/2024/psv/GHCNh_<station>_2024.psv`

### Stations

12 South Indian (peninsular) ICAO-network stations, verified against the GHCNh
station list and against actual downloaded 2024 observations:

| Station ID | Name | Latitude | Longitude | Elev. (m) |
|---|---|---|---|---|
| INI0000VOBL | Bangalore Intl Airport | 13.2000 | 77.7000 | 915.0 |
| INI0000VOMM | Chennai Intl | 12.9944 | 80.1805 | 15.8 |
| INI0000VOHS | Hyderabad Intl Airport | 17.2333 | 78.4167 | 617.0 |
| INI0000VOCI | Cochin Intl | 10.1520 | 76.4019 | 9.1 |
| INI0000VOTV | Thiruvananthapuram Intl | 8.4821 | 76.9201 | 4.6 |
| INI0000VOCL | Calicut | 11.1368 | 75.9553 | 104.2 |
| INI0000VOMY | Mysore | 12.3000 | 76.7000 | 767.0 |
| INI0000VOGO | Goa Intl | 15.3808 | 73.8314 | 56.1 |
| INI0000VOTK | Tuticorin | 8.7167 | 78.0333 | 25.9 |
| INI0000VOAR | Arkonam | 13.0712 | 79.6912 | 80.8 |
| INI0000VOSM | Salem | 11.7833 | 78.0656 | 307.2 |
| INI0000VOTP | Tirupati | 13.6325 | 79.5433 | 106.7 |

All 12 have near-complete 2024 coverage of temperature, relative humidity and
pressure. Total: 147,451 raw observation slots across the 12 station-year
files (sum of row counts; per-variable non-null counts are 147,390 / 147,365 /
147,314 before QC screening).

### Variables retained

- `temp`: air temperature (2 m), °C.
- `rhum`: relative humidity, percent. Derived (Measurement_Code `D`) from air
  temperature and dew point where applicable; derived count retained.
- `pressure_altimeter_hpa`: pressure reduced to mean sea level, hPa, read from
  the GHCNh `altimeter` column. **Not** `station_level_pressure` or
  `sea_level_pressure` (both are empty for Indian GHCNh stations).

---

## 3. Geographic graph methodology (Graph Model A)

- **Nodes:** 12 stations. Node attributes: station ID, name, latitude,
  longitude, elevation, and aggregated 2024 data coverage (hour bins, observation
  counts, coverage fractions).
- **Edges:** geographic proximity. Pairwise great-circle distances computed with
  the haversine formula (Earth radius 6371.0088 km).
- **Construction:** k-nearest neighbours with k=4. Each station connects to its
  4 nearest geographic neighbours. Because the graph is undirected, symmetrisation
  may add edges, so degrees are >= 4.
- **Edge attributes:** `distance_km` (great-circle distance) and `weight`
  (= 1 / distance_km), a proximity weight. Closer stations = stronger weight.
- **Properties:** undirected, no self-loops, connected.

### Result

- Nodes: 12; Edges: 32; Density: 0.485; Connected components: 1
  (fully connected); Average clustering: 0.707; Average shortest path length:
  1.61 hops.

### Interpretation

Degree centrality identifies geographically central stations (e.g. Bangalore and
Calicut have high geographic degree). Betweenness identifies stations that act
as geographic bridges. **Geographic proximity does not imply weather similarity;
this graph models physical network topology only.**

---

## 4. Correlation graph methodology (Graph Model B)

- **Nodes:** same 12 stations.
- **Temperature anomalies:** station hourly temperature minus that station's
  2024 monthly-mean climatology (removes the shared seasonal cycle so
  correlation reflects weather-anomaly co-variation, not seasonality).
- **Overlap:** only valid overlapping (non-missing) observations are used for
  each pairwise Pearson correlation. No forward filling.
- **Minimum overlap:** 720 overlapping station-hours (~one 30-day month at
  hourly resolution). Pairs below this get no edge.
- **Threshold:** |Pearson r| > 0.5 (documented, defensible initial value;
  sensitivity tested below).
- **Edge attributes:** `correlation` (signed), `abs_correlation`, `n_overlap`.
- **Properties:** undirected, no self-loops, connected.

### Pearson correlation limitations

Pearson captures only linear relationships and is sensitive to outliers and to
sample size. With irregular reporting, correlations estimated from few
overlaps are less reliable; overlap counts are reported for every pair so the
reader can judge reliability. A negative correlation means stations tend to
have opposite-signed anomalies — not "dissimilar" in a causal sense.

### Sensitivity analysis (threshold)

| Threshold | Full-year edges |
|---|---|
| \|r\| > 0.3 | 66 |
| \|r\| > 0.5 | 63 |
| \|r\| > 0.7 | 21 |

The network is dense at |r| > 0.5 (63 of 66 possible edges = density 0.955),
indicating strong temperature-anomaly co-variation across South India in 2024.

### Result

- Nodes: 12; Edges: 63; Density: 0.955; Connected components: 1; Average
  clustering: 0.960; Average shortest path length: 1.05 hops.

---

## 5. SNA metrics and interpretations

Metrics computed for both graphs (NetworkX):

| Metric | Geographic | Correlation | Meaning (weather context) |
|---|---|---|---|
| Nodes | 12 | 12 | Weather stations |
| Edges | 32 | 63 | Links (proximity / anomaly correlation) |
| Density | 0.485 | 0.955 | Fraction of possible links present |
| Components | 1 | 1 | All stations mutually reachable |
| Avg clustering | 0.707 | 0.960 | Local cliquishness of stations |
| Avg shortest path | 1.61 | 1.05 | Mean hops between stations |

Top stations by degree centrality:

| Station | Geo degree centrality | Corr degree centrality | Geo betweenness | Corr betweenness |
|---|---|---|---|---|
| Bangalore (VOBL) | 0.727 | 1.000 | 0.150 | 0.006 |
| Calicut (VOCL) | 0.636 | 1.000 | 0.135 | 0.006 |
| Salem (VOSM) | 0.727 | 0.818 | 0.255 | 0.000 |
| Chennai (VOMM) | 0.455 | 1.000 | 0.011 | 0.006 |

**Caveat:** Centrality quantifies network position, not meteorological
importance. A high-centrality station is not "more important" weather-wise;
it is topologically central in the chosen graph.

PageRank was computed on both undirected graphs (treated as bidirectional)
as a complementary centrality measure; values are broadly uniform because both
graphs are dense/connected.

---

## 6. Community detection

Algorithm: NetworkX greedy modularity maximisation
(`nx.algorithms.community.greedy_modularity_communities`), default resolution
(1.0). No station is forced into a community.

### Result

The full-year correlation network resolves as **one community** containing all
12 stations. This indicates that, at the |r| > 0.5 threshold, the South Indian
stations behave as a single temperature-anomaly community in 2024 — consistent
with the high density (0.955) and short average path length.

### Geographic comparison

Because all stations fall into one community, the community detection does not
split the network into geographically distinct clusters. Geographically close
stations (e.g. the Kerala/Tamil Nadu coastal cluster: Cochin, Calicut,
Thiruvananthapuram; the interior cluster: Bangalore, Chennai, Hyderabad,
Salem, Tirupati, Arkonam, Mysore) all belong to the same community, showing
that geographically proximate stations *do* show similar temperature-anomaly
patterns — but the network is too dense at this threshold to resolve finer
sub-communities.

---

## 7. Bipartite analysis (compulsory)

A station-variable bipartite graph was built:

- Node set 1: 12 stations (bipartition 0).
- Node set 2: 3 variables — temperature, relative humidity, pressure
  (altimeter) (bipartition 1).
- Edge: station-variable pair where the station has >=1 valid observation for
  that variable. Edge attributes: observation count, coverage fraction.
- Variable nodes labelled: humidity marked as `derived_or_direct` (Code D);
  pressure labelled as `altimeter`.

### Result

- Nodes: 15 (12 stations + 3 variables); Edges: 36 (complete: every station
  observes all 3 variables).
- Station-node degree: 3 for every station (complete variable coverage).
- Variable-node degree: 12 for every variable (all stations observe it).

### Bipartite projections

- **Station projection:** complete graph K12 (66 edges) — all stations share
  all 3 variables, weight = 3 shared variables for every pair.
- **Variable projection:** complete graph K3 (3 edges) — all variable pairs
  co-observed by all 12 stations, weight = 12.

### Interpretation

Every station provides complete coverage of all three variables, so no single
station stands out as "most complete." The bipartite model's purpose is to
represent availability structure, not station-to-station similarity; it is
distinct from the geographic and correlation networks.

---

## 8. Graph isomorphism (compulsory)

Correlation-network snapshots were built for four quarters of 2024 using the
same preprocessing, overlap requirement (720 hours) and threshold (|r| > 0.5):

- Q1 Jan-Mar: 65 edges
- Q2 Apr-Jun: 59 edges
- Q3 Jul-Sep: 47 edges
- Q4 Oct-Dec: 49 edges

All snapshots share the same 12-station node set.

### Isomorphism results

No pair of quarterly snapshots is exactly graph-isomorphic (GraphMatcher
returned `False` for all 6 pairs). Edge sets change across seasons:

| Comparison | Edges Q1 | Edges Q2 | Added | Removed | Common | Jaccard |
|---|---|---|---|---|---|---|
| Q1 vs Q2 | 65 | 59 | 0 | 6 | 59 | 0.908 |
| Q1 vs Q3 | 65 | 47 | 0 | 18 | 47 | 0.723 |
| Q1 vs Q4 | 65 | 49 | 0 | 16 | 49 | 0.754 |
| Q2 vs Q3 | 59 | 47 | 0 | 12 | 47 | 0.797 |
| Q2 vs Q4 | 59 | 49 | 3 | 13 | 46 | 0.742 |
| Q3 vs Q4 | 47 | 49 | 11 | 9 | 38 | 0.655 |

Jaccard similarity (edge-set overlap) ranges 0.655–0.908, showing high but not
perfect structural stability across quarters. Q3 (monsoon) has the fewest edges
(47), suggesting weaker temperature-anomaly correlation during that period.

### Graph edit distance (GED)

Graph edit distance was computed for all 6 quarterly snapshot pairs using
identity-preserving graph edit distance (station identifiers enforced via node
attributes). All pairs completed within the 30-second subprocess timeout:

| Pair | GED | Edges added | Edges removed | Edges common |
|---|---|---|---|---|
| Q1 vs Q2 | 6 | 0 | 6 | 59 |
| Q1 vs Q3 | 18 | 0 | 18 | 47 |
| Q1 vs Q4 | 16 | 0 | 16 | 49 |
| Q2 vs Q3 | 12 | 0 | 12 | 47 |
| Q2 vs Q4 | 16 | 3 | 13 | 46 |
| Q3 vs Q4 | 20 | 11 | 9 | 38 |

Every value equals edges_added + edges_removed, which is the theoretical
minimum when station identity is fixed (each differing edge requires at least
one edit; deleting/inserting exactly those edges achieves that cost). No
result is recorded as None, zero, or approximate. Jaccard similarity
(0.655-0.908) is reported as a complementary measure, not a substitute for
GED.

---

## 9. Network resilience analysis (compulsory)

Simulated node-removal experiments on both graphs (reproducible random seed
42). This is a simulated network-robustness study, not a real-world
station-failure experiment.

Scenarios:
- **Random:** uniformly random station removal.
- **Targeted degree:** remove highest-degree station.
- **Targeted betweenness:** remove highest-betweenness station.

Measured after each removal: components, largest-component size and fraction,
average shortest path length.

### Result summary (largest component fraction after 5 removals,
5 seeded random trials averaged; targeted removal recalculated after each step)

| Graph | Random | Targeted degree | Targeted betweenness |
|---|---|---|---|
| Geographic | 0.5167 | 0.5833 | 0.5833 |
| Correlation | 0.5833 | 0.5833 | 0.5833 |

The geographic graph fragments faster under random removal than under
targeted removal in this small dense network (random 0.5167 vs targeted 0.5833
fraction of original nodes after 5 removals), illustrating that targeted-vs-
random effects depend on topology and that random removal can sometimes hit
structurally important nodes by chance. The correlation graph stays connected
(largest-component fraction of remaining nodes = 1.0 for all scenarios) because
of its high density. **This is a simulation on a 12-node network, not evidence
about real station reliability.**

---

## 10. Results and visualizations

Ten figures generated under `outputs/sna/visualizations/`:

1. `fig1_geographic_map.png` — stations on actual lat/lon with proximity edges.
2. `fig2_geographic_topology.png` — geographic graph topology (spring layout).
3. `fig3_correlation_network.png` — correlation network (green=positive, red=negative).
4. `fig4_correlation_heatmap.png` — full Pearson correlation matrix.
5. `fig5_degree_centrality_comparison.png` — geographic vs correlation degree centrality.
6. `fig6_betweenness_centrality_comparison.png` — geographic vs correlation betweenness.
7. `fig7_community_detection.png` — community assignments (correlation network).
8. `fig8_bipartite_graph.png` — station-variable bipartite graph.
9. `fig9_temporal_snapshots.png` — four quarterly correlation snapshots.
10. `fig10_resilience_curves.png` — resilience curves (random vs targeted).

All figures have titles, axis labels, legends, units and readable station labels.

### Output files

All under `outputs/sna/`: GraphML graphs, CSV edge lists, node tables, distance
matrices, correlation matrices, overlap matrices, QC reports, metrics tables,
resilience tables, community assignments, snapshot comparisons, visualizations.

---

## 11. Limitations

- Only 12 stations, all in South India; results do not generalise nationally.
- Pressure comes from the `altimeter` column (sea-level-reduced), not raw
  station pressure; Indian GHCNh `station_level_pressure`/`sea_level_pressure`
  are empty.
- Relative humidity is largely derived (Code D) from temperature + dew point,
  not directly measured.
- Correlation assumes linear relationships; Pearson is sensitive to outliers
  and sample size; sparse stations (Arkonam, Mysore, Salem, Tuticorin report
  < 60% of hourly slots) yield less reliable correlations.
- One community at |r| > 0.5 is partly an artefact of the dense threshold;
  finer structure may exist at lower thresholds or with different variables.
- Graph edit distance computed for all 6 quarterly pairs with station identity
  enforced (Q1-Q2: 6, Q1-Q3: 18, Q1-Q4: 16, Q2-Q3: 12, Q2-Q4: 16, Q3-Q4: 20).
  All values equal edges_added + edges_removed and are exact minima; none are
  timed out or approximate. Jaccard similarity is retained as a complementary
  measure, not a substitute for GED.
- Resilience analysis is a small-network simulation, not a real-world failure
  experiment.
- Centrality != meteorological importance; proximity != weather similarity.

---

## 12. Reproducibility instructions

1. Environment: Python 3.13.3, Windows 11. Dependencies (added to
   `requirements.txt`): `networkx==3.7` (existing: pandas, numpy, scikit-learn,
   pytest, streamlit, matplotlib).
2. Phase 1 data: `data/sna/cleaned/skyguard_sna_hourly_2024.csv` already built
   from the 12 raw GHCNh PSV files in `data/sna/raw/`.
3. Run Phase 2:
   ```
   cd C:\Users\vidis\Desktop\SkyGuard-AI
   python -m src.sna.build_graphs
   ```
4. Tests:
   ```
   python -m pytest
   ```
   All 288 tests pass (211 pre-existing SkyGuard AI tests + 77 SNA tests).
5. Original dataset integrity:
   `data/skyguard_cleaned_data.csv` SHA-256 =
   `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`
   (unchanged).

---

## 13. References

- NOAA NCEI, Global Historical Climatology Network hourly (GHCNh), v1.1.0:
  https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly
- GHCNh documentation:
  https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh_DOCUMENTATION.pdf
- GHCNh station list:
  https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh-station-list.txt
- NetworkX: https://networkx.org/ (v3.7 used)
- Dunn et al. (2016) QC methodology, cited in GHCNh documentation.
