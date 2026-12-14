# SkyGuard AI — FUNCTION REFERENCE
### Exact functions, file paths and line numbers (for "open the file and show me" moments)

Every entry below was verified by opening the file. Line numbers = current working tree.
**Bold** = the primary answer when the guide asks "which function does X?"

---

## 1. Load the station dataset

| Function | File | Line |
|---|---|---|
| **`load_all_stations()`** — loads all 12 PSV files | `src/sna/station_loader.py` | **203** |
| `load_station_file()` — one station's PSV → DataFrame | `src/sna/station_loader.py` | **128** |
| `MISSING_SENTINEL = 9999.9` — NOAA missing-value code | `src/sna/station_loader.py` | 31 |
| `_coerce_numeric()` — safe numeric parsing | `src/sna/station_loader.py` | 115 |
| `station_info()` — station metadata helper | `src/sna/station_loader.py` | 243 |
| `STATION_SELECTION` / `STATION_IDS` / `_STATION_METADATA` / `get_all_stations()` | `src/sna/station_selection.py` | 19 / 34 / 55 / **89** |
| *(downstream consumer)* `build_graphs.py::run()` loads the **cleaned** CSV with `pd.read_csv` | `src/sna/build_graphs.py` | 54–58 |
| *(single-station original pipeline, NOT SNA)* `load_observations()` | `src/data_loader.py` | 64 |

## 2. Clean and prepare observations

| Function | File | Line |
|---|---|---|
| **`prepare_station_hourly()`** — clean + aggregate one station to hourly grid | `src/sna/data_preparation.py` | **152** (hourly mean aggregation **282–323**) |
| `prepare_all_stations()` — loop over 12 stations | `src/sna/data_preparation.py` | **357** |
| `_apply_plausibility()` — range checks → NaN | `src/sna/data_preparation.py` | 128 |
| `_qc_screen_mask()` — QC-code screening mask | `src/sna/data_preparation.py` | 140 |
| `PLAUSIBILITY_LIMITS` — valid value ranges | `src/sna/data_preparation.py` | 35 |
| `SCREEN_QC_CODES` — suspect QC codes | `src/sna/data_preparation.py` | 46 |
| `QCStats` — counts of every rejection (missing-value report) | `src/sna/data_preparation.py` | 84 |
| **`build()`** — full Part-1 pipeline entry | `src/sna/build_dataset.py` | **296** (`__main__` at 329) |

## 3. Calculate geographical distances

| Function | File | Line |
|---|---|---|
| **`haversine_km()`** — great-circle distance formula | `src/sna/graph_builder.py` | **40** |
| **`build_distance_matrix()`** — 12×12 pairwise km matrix | `src/sna/graph_builder.py` | **52** |
| Used inside | `build_geographic_graph()` | `src/sna/graph_builder.py` 87 |

## 4. Construct the geographical kNN graph

| Function | File | Line |
|---|---|---|
| **`build_geographic_graph(cleaned, k=4)`** — k-nearest-neighbour graph | `src/sna/graph_builder.py` | **87** |
| `save_geographic_outputs()` — writes nodes/edges CSV + GraphML | `src/sna/graph_builder.py` | 152 |
| Called from | `build_graphs.py` | **70** (`G_geo, dist = build_geographic_graph(cleaned, k=4)`) |
| Note | annotated `-> nx.Graph` but **actually returns `(G, dist)` tuple** | verified at call site `build_graphs.py:70` |

## 5. Calculate temperature correlations

| Function | File | Line |
|---|---|---|
| **`compute_temperature_anomalies()`** — temp minus monthly climatology | `src/sna/correlation_graph.py` | **48** |
| **Pearson correlation** — `np.corrcoef`-equivalent pairwise r | `src/sna/correlation_graph.py` | **117** (inside `build_correlation_graph`) |
| `CORR_THRESHOLD = 0.5` — edge threshold on \|r\| | `src/sna/correlation_graph.py` | 45 |
| `MIN_OVERLAP_HOURS = 720` — minimum overlapping valid hours | `src/sna/correlation_graph.py` | 42 |

## 6. Construct the correlation graph

| Function | File | Line |
|---|---|---|
| **`build_correlation_graph(cleaned)`** → `(G, corr_matrix, overlap_matrix)` | `src/sna/correlation_graph.py` | **70** (edge added at **131–135**) |
| `save_correlation_outputs()` | `src/sna/correlation_graph.py` | 148 |
| Called from | `build_graphs.py` | **83** |

## 7. Calculate centrality metrics

| Function | File | Line |
|---|---|---|
| **`compute_node_metrics(G)`** — all node metrics | `src/sna/network_analysis.py` | **68** |
| — NetworkX calls: degree, degree centrality, betweenness, closeness, clustering, PageRank | `src/sna/network_analysis.py` | **73–78** |
| `compute_network_summary(G, name)` — density, avg clustering, components, path length | `src/sna/network_analysis.py` | **94** |
| `metrics_dataframe()` — list → DataFrame | `src/sna/network_analysis.py` | 136 |
| Called from | `build_graphs.py` | 75–78 (geo), 88–91 (corr) |

## 8. Detect communities

| Function | File | Line |
|---|---|---|
| **`detect_communities(G)`** → `(list[frozenset], assignment)` | `src/sna/community_detection.py` | **28** |
| — NetworkX `greedy_modularity_communities` call | `src/sna/community_detection.py` | **43** |
| `communities_dataframe()` | `src/sna/community_detection.py` | 61 |
| `save_community_outputs()` → `community_assignments.csv` | `src/sna/community_detection.py` | 78 |
| Called from | `build_graphs.py` | **100** (on the correlation graph) |

## 9. Construct bipartite networks

| Function | File | Line |
|---|---|---|
| **`build_bipartite_graph(cleaned)`** — 12 stations × 3 variables | `src/sna/bipartite.py` | **44** |
| `VARIABLES` — temp / rhum / altimeter pressure definitions | `src/sna/bipartite.py` | 31 |
| `bipartite_projection_stations()` / `bipartite_projection_variables()` | `src/sna/bipartite.py` | **97** / **107** |
| `weighted_station_summary()` / `weighted_variable_summary()` | `src/sna/bipartite.py` | **143** / **200** |
| `save_bipartite_outputs()` / `save_bipartite_weighted_outputs()` | `src/sna/bipartite.py` | 117 / 247 |
| Called from | `build_graphs.py` | **107–119** |

## 10. Generate quarterly graphs and calculate GED

| Function | File | Line |
|---|---|---|
| **`build_all_snapshots(cleaned)`** — four quarterly correlation graphs | `src/sna/isomorphism.py` | **99** |
| `build_quarter_snapshot()` — one quarter's graph | `src/sna/isomorphism.py` | **74** |
| `QUARTERS` — Q1 Jan–Mar … Q4 Oct–Dec 2024 | `src/sna/isomorphism.py` | 47 |
| **`compute_graph_edit_distance()`** — GED calculation | `src/sna/isomorphism.py` | **150** |
| `_ged_subprocess_worker()` — GED in killable subprocess | `src/sna/isomorphism.py` | 117 |
| `GED_TIMEOUT_SEC = 30` | `src/sna/isomorphism.py` | 56 |
| **`compare_snapshots()`** — isomorphism + GED + Jaccard for all 6 pairs | `src/sna/isomorphism.py` | **208** (`GraphMatcher` **248**, GED call **252**, Jaccard **258–262**) |
| `save_isomorphism_outputs()` → `snapshot_comparison.csv` | `src/sna/isomorphism.py` | 295 |
| Called from | `build_graphs.py` | **124–126** |

## 11. Perform resilience experiments

| Function | File | Line |
|---|---|---|
| **`run_resilience(G, name)`** — runs all 3 strategies × steps 0–5 | `src/sna/resilience.py` | **224** |
| `resilience_random()` — random node removal, seeds **42–46** averaged | `src/sna/resilience.py` | **86** (`RANDOM_SEED=42` :44, `RANDOM_TRIALS=5` :45) |
| `resilience_targeted()` — greedy re-ranking each step | `src/sna/resilience.py` | **159** (re-rank lines **184–187**) |
| `_resilience_metrics()` — components, LCC fractions, path length | `src/sna/resilience.py` | **62** |
| `save_resilience_outputs()` | `src/sna/resilience.py` | (called at `build_graphs.py:134–135`) |
| Called from | `build_graphs.py` | **132–133** |

## 12. Return results through backend API endpoints

| Item | File | Line |
|---|---|---|
| `GET /api/sna/overview` → network_summary.csv | `backend/main.py` | **304** |
| `GET /api/sna/metrics` → combined_node_metrics.csv | `backend/main.py` | **311** |
| `GET /api/sna/geographic` → geographic_nodes/edges.csv | `backend/main.py` | **317** |
| `GET /api/sna/correlation` → correlation_edges.csv | `backend/main.py` | **325** |
| `GET /api/sna/bipartite` → bipartite_edges.csv | `backend/main.py` | **332** |
| `GET /api/sna/bipartite/weighted` → weighted summaries | `backend/main.py` | **339** |
| `GET /api/sna/communities` → community_assignments.csv | `backend/main.py` | **348** |
| `GET /api/sna/isomorphism` → snapshot_comparison.csv | `backend/main.py` | **354** |
| `GET /api/sna/resilience` → 6 resilience CSVs | `backend/main.py` | **360** |
| `_read_csv()` — CSV → JSON records | `backend/main.py` | **289** |
| Static mount of `frontend/dist` | `backend/main.py` | **377–380** |

## 13. Display graphs and metrics in React components

> Display only — none of these compute analysis values.

| Component / symbol | File | Line |
|---|---|---|
| App entry (`createRoot`) | `frontend/src/main.tsx` | 6–10 |
| Routes (`/`, `/stations`, `/construction`, `/metrics`, `/communities`, `/temporal`, `/resilience`, …) | `frontend/src/Root.tsx` | **63–73** |
| Vite proxy `/api` → `127.0.0.1:8000` | `frontend/vite.config.ts` | **14–16** |
| **`GeoGraph`** — canvas map of the geographic graph | `frontend/src/components/GeoGraph.tsx` | default export **87** |
| **`ForceDirectedGraph`** — force layout of correlation graph (`FORCE_ITERATIONS = 1000`) | `frontend/src/components/ForceDirectedGraph.tsx` | export **76**, constant **29** |
| Overview page fetches + map | `frontend/src/pages/OverviewPage.tsx` | 64–65, `<GeoGraph` 157 |
| Stations page | `frontend/src/pages/StationsPage.tsx` | 56–57, `<GeoGraph` 159 |
| Construction page (both graphs side by side) | `frontend/src/pages/ConstructionPage.tsx` | fetch 73–75, `<GeoGraph` **215**, `<ForceDirectedGraph` **257** |
| Metrics page (centrality tables) | `frontend/src/pages/MetricsPage.tsx` | fetch **55–56** |
| Communities + bipartite page | `frontend/src/pages/CommunitiesPage.tsx` | fetch **63–65**, sections 133/180/212/246 |
| Temporal page (quarterly + GED) | `frontend/src/pages/TemporalPage.tsx` | fetch **44**, quarterly h3 **109**, GED h3 **168** |
| Resilience page (charts + step selector) | `frontend/src/pages/ResiliencePage.tsx` | `STEPS` 53, `toPoints` 72, `stepRows` 85, `ProgressionChart` **130**, `selectedStep` 221, fetch **230**, charts h2 419 |
| Landing SNA act (all 9 endpoints) | `frontend/src/landing/ActSNA.tsx` | **182–193** |

---

## Bonus — matplotlib display functions (PNG generation, Python side)

All in `src/sna/visualization.py` (display, not calculation):
`plot_geographic_map` **51**, `plot_geographic_topology` 86, `plot_correlation_network` 115, `plot_correlation_heatmap` 145, `plot_centrality_comparison` 178, `plot_betweenness_comparison` 209, `plot_communities` 239, `plot_bipartite` 282, `plot_weighted_bipartite` 320, `plot_snapshots` 362, `plot_resilience` **389**, `resilience_dataframe` 440.
