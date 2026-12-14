# SkyGuard AI — CODE MAPPING (file → project section)

**Purpose:** Open the exact source file the moment your guide asks "where is X implemented?"
**Method:** Every file below was opened and read; every line number was produced by grep/read on the current working tree. Nothing is inferred from filenames alone.

**Project:** SkyGuard AI: Social Network Analysis of a 12-Station South Indian Weather Network.
**Verification date:** current session. Test suite re-run today: **319 passed in 61.77 s** (`python -m pytest`).

> ⚠️ **Two documented-vs-actual discrepancies (be honest if asked):**
> 1. `README.md:132` and `docs/sna_graph_analysis.md:396` claim **288 tests**. That is stale — the current suite is **319 passed** (verified today).
> 2. `docs/sna_graph_analysis.md:390` documents `python -m src.sna.build_graphs`. The Phase‑1 command `python -m src.sna.build_dataset` exists as a `__main__` guard in code (`build_dataset.py:329`) but is **not written in any doc and was not executed** during this inspection (running it would rewrite outputs, which is prohibited). Label it "code-verified, not executed".

---

## 0. The three parts at a glance

| Part | Calculation (Python) | Display only |
|---|---|---|
| **Part 1 — Dataset Collection & Preprocessing** | `src/sna/station_selection.py`, `src/sna/station_loader.py`, `src/sna/data_preparation.py`, `src/sna/build_dataset.py` | — |
| **Part 2 — Network Construction & Modelling** | `src/sna/graph_builder.py`, `src/sna/correlation_graph.py`, `src/sna/bipartite.py`, orchestrated by `src/sna/build_graphs.py` | `src/sna/visualization.py` (matplotlib PNGs) |
| **Part 3 — Analysis, Evaluation & Visualization** | `src/sna/network_analysis.py`, `src/sna/community_detection.py`, `src/sna/isomorphism.py`, `src/sna/resilience.py` | `src/sna/visualization.py` (PNGs), all of `frontend/src/**` (React) |
| **API layer (bridge)** | `backend/main.py` — reads saved CSVs, returns JSON (no recomputation) | — |

**SNA-only subsystem:** `src/sna/` + `data/sna/` + `outputs/sna/` + the `/api/sna/*` endpoints + SNA React pages.
Everything else in the repo (anomaly detection, Live Weather, legacy Streamlit) is a *different* subsystem — see §8.

---

## 1. PART 1 — Dataset Collection and Preprocessing

### 1.1 `src/sna/station_selection.py` — which 12 stations, and their coordinates
- **Purpose:** Single source of truth for the 12 South Indian GHCNh stations: IDs, display names, lat/lon/elevation, year window.
- **Key symbols (verified lines):**
  - `STATION_SELECTION` — line **19** (ordered list of `(station_id, display_name)` tuples)
  - `STATION_IDS` — line **34**, `STATION_NAMES` — line **35**
  - `YEAR = 2024` — line **38**; `EXPECTED_YEAR_START` **39**; `EXPECTED_YEAR_END` **40**
  - `class Station` — line **44** (dataclass: id, name, latitude, longitude, elevation_m)
  - `_STATION_METADATA` — line **55** (station_id → name, lat, lon, elevation)
  - `get_station()` — line **71**; `get_all_stations()` — line **89**; `is_verified()` — line **94**
- **Project section:** Part 1 (station metadata & geographical coordinates).
- **Depends on / called by:** no project imports (pure data). Imported by `station_loader.py`, `data_preparation.py`, `graph_builder.py`, `correlation_graph.py`, `community_detection.py`, `bipartite.py`.

### 1.2 `src/sna/station_loader.py` — reads the raw station files
- **Purpose:** Parses NOAA GHCNh station-year **PSV** (pipe-separated) files from `data/sna/raw/` into pandas DataFrames. Never drops raw observations; keeps suspect QC rows for later reporting.
- **Key functions:**
  - `MISSING_SENTINEL = 9999.9` (missing-value code) — line **31**
  - `_coerce_numeric()` — line **115** (safe numeric conversion)
  - `load_station_file()` — line **128** (one PSV file → DataFrame)
  - `load_all_stations()` — line **203** (all 12 files → one DataFrame + station map)
  - `station_info()` — line **243** (metadata helper)
- **Project section:** Part 1 (load station dataset).
- **Depends on:** `station_selection.py` (station list). **Called by:** `data_preparation.py` (import at `data_preparation.py:26`), `build_dataset.py`.

### 1.3 `src/sna/data_preparation.py` — cleaning and preprocessing
- **Purpose:** Missing-value handling, plausibility range checks, QC-code screening, and aggregation of irregular observations onto a common **hourly grid** per station.
- **Key symbols:**
  - `PLAUSIBILITY_LIMITS` — line **35** (valid ranges per variable)
  - `SCREEN_QC_CODES` — line **46** (QC codes screened to NaN)
  - `class QCStats` — line **84** (counts of every rejection → QC summary)
  - `_apply_plausibility()` — line **128**; `_qc_screen_mask()` — line **140**
  - `prepare_station_hourly()` — line **152** (the core cleaning routine for one station; **hourly mean aggregation at lines 282–323**)
  - `prepare_all_stations()` — line **357** (loops all 12 stations)
- **Project section:** Part 1 (data cleaning, missing-value handling, hourly preparation).
- **Depends on:** `station_loader.py` (`MISSING_SENTINEL`, `load_all_stations`), `station_selection.py`. **Called by:** `build_dataset.py`.

### 1.4 `src/sna/build_dataset.py` — Part 1 orchestrator (entry point)
- **Purpose:** End-to-end Phase‑1 build: load 12 raw PSV files → clean → hourly grid → write dataset + quality reports.
- **Key functions:** `build()` — line **296**; `if __name__ == "__main__": build()` — line **329**.
- **Writes (docstring lines 11–18):**
  - `data/sna/metadata/station_metadata.csv`
  - `data/sna/cleaned/skyguard_sna_hourly_2024.csv`
  - `outputs/sna/data_quality/per_station_coverage.csv`
  - `outputs/sna/data_quality/missing_data_report.csv`
  - `outputs/sna/data_quality/qc_summary.csv`
  - `outputs/sna/data_quality/dataset_provenance.md`
- **Command (code-verified, NOT executed):** `python -m src.sna.build_dataset`
- **Project section:** Part 1 entry point.

### 1.5 Part 1 data files (inputs/outputs, not code)
- `data/sna/raw/GHCNh_INI0000XXXX_2024.psv` × 12 — raw downloaded observations
- `data/sna/cleaned/skyguard_sna_hourly_2024.csv` — the cleaned hourly dataset (input to Part 2/3)
- `data/sna/metadata/station_metadata.csv` — station coordinates/coverage
- `outputs/sna/data_quality/*` — coverage, missing-data, QC reports

---

## 2. PART 2 — Network Construction and Modelling

### 2.1 `src/sna/graph_builder.py` — geographic kNN graph (Graph Model A)
- **Purpose:** Great-circle distances + k-nearest-neighbour undirected graph over the 12 stations (k = 4).
- **Key functions:**
  - `haversine_km()` — line **40** (haversine distance formula)
  - `build_distance_matrix()` — line **52** (12×12 pairwise km matrix)
  - `build_geographic_graph(cleaned, k=4)` — line **87** — *kNN graph construction*
    - ⚠️ **Actual-implementation detail:** annotated `-> nx.Graph` but actually **returns a tuple `(G, dist)`** (callers unpack it, e.g. `build_graphs.py:70`).
    - Edge weight = 1 / distance (km); no self-loops; symmetric/undirected.
  - `save_geographic_outputs()` — line **152** (writes `outputs/sna/geographic/geographic_nodes.csv`, `geographic_edges.csv`, …)
- **Project section:** Part 2 (geographical network using K-Nearest Neighbours; nodes/edges/attributes).
- **Depends on:** `station_selection.py`. **Called by:** `build_graphs.py:70–71`.

### 2.2 `src/sna/correlation_graph.py` — temperature-correlation graph (Graph Model B)
- **Purpose:** Pearson correlation of **temperature anomalies** between station pairs → thresholded correlation graph.
- **Key symbols/functions:**
  - `MIN_OVERLAP_HOURS = 720` — line **42** (pairs need ≥720 overlapping valid hours)
  - `CORR_THRESHOLD = 0.5` — line **45** (edge if |r| > 0.5)
  - `compute_temperature_anomalies()` — line **48** (hourly temp − station monthly-mean climatology, removes seasonality)
  - `build_correlation_graph()` — line **70** — **Pearson correlation computed at line 117**, **edge added at lines 131–135**; returns `(G, corr_matrix, overlap_matrix)`
  - `save_correlation_outputs()` — line **148**
- **Project section:** Part 2 (temperature correlations; correlation graph).
- **Depends on:** `station_selection.py`. **Called by:** `build_graphs.py:83–84`.

### 2.3 `src/sna/bipartite.py` — bipartite station-variable network
- **Purpose:** Two node sets — 12 stations × 3 variables (temperature, relative humidity, altimeter pressure) — edges = valid-observation availability, plus weighted coverage summaries and projections.
- **Key symbols:**
  - `VARIABLES` — line **31**
  - `build_bipartite_graph(cleaned)` — line **44**
  - `bipartite_projection_stations()` — line **97**; `bipartite_projection_variables()` — line **107**
  - `save_bipartite_outputs()` — line **117**
  - `weighted_station_summary()` — line **143**; `weighted_variable_summary()` — line **200**
  - `save_bipartite_weighted_outputs()` — line **247**
- **Project section:** Part 2 (bipartite station-variable network).
- **Depends on:** `station_selection.py`. **Called by:** `build_graphs.py:107–119`.

### 2.4 `src/sna/build_graphs.py` — Part 2 + Part 3 orchestrator (entry point)
- **Purpose:** Runs the whole analysis pipeline in order and writes every artifact under `outputs/sna/`.
- **`run()` — line 50**, stage-by-stage (verified):
  | Stage | Lines |
  |---|---|
  | Load cleaned dataset (`pd.read_csv`) | 54–58 |
  | Create output directories | 60–65 |
  | Geographic graph + metrics + plots | 70–79 |
  | Correlation graph + metrics + plots | 83–95 |
  | Community detection | 100–102 |
  | Bipartite graph + weighted + projections | 107–119 |
  | Quarterly snapshots + GED comparison | 124–127 |
  | Resilience experiments (geo + corr) | 132–137 |
  | Network summary CSV + combined metrics CSV | 142–157 |
- **`if __name__ == "__main__": run()`** — lines **169–170**.
- **Documented command:** `python -m src.sna.build_graphs` (`docs/sna_graph_analysis.md:390`).
- **Project section:** Part 2 + Part 3 entry point.

---

## 3. PART 3 — Network Analysis, Evaluation and Visualization

### 3.1 `src/sna/network_analysis.py` — centralities, density, clustering
- **Purpose:** All node-level and network-level metrics for both graphs.
- **Key functions:**
  - `compute_node_metrics(G)` — line **68** — the NetworkX calls are at **lines 73–78**: `nx.degree`, `nx.degree_centrality`, `nx.betweenness_centrality`, `nx.closeness_centrality`, `nx.clustering`, `nx.pagerank`
  - `compute_network_summary(G, name)` — line **94** (nodes, edges, density, avg clustering, components, avg path length)
  - `metrics_dataframe(list)` — line **136** (metrics list → DataFrame)
- **Project section:** Part 3 (degree & degree centrality, betweenness, closeness, clustering coefficient, network density).
- **Called by:** `build_graphs.py:75–78, 88–91`.

### 3.2 `src/sna/community_detection.py` — community detection
- **Purpose:** Greedy modularity (Louvain-like) partition of the **correlation** graph.
- **Key functions:**
  - `detect_communities(G)` — line **28**; the NetworkX call `greedy_modularity_communities` is at line **43**
  - `communities_dataframe()` — line **61**
  - `save_community_outputs()` — line **78** (→ `outputs/sna/communities/community_assignments.csv`)
- **Project section:** Part 3 (community detection).
- **Called by:** `build_graphs.py:100–101`.

### 3.3 `src/sna/isomorphism.py` — quarterly snapshots + Graph Edit Distance
- **Purpose:** Builds four quarterly correlation-graph snapshots (Q1–Q4 2024) with the same rules as the full-year graph, then compares every pair via isomorphism test, GED, and edge-set Jaccard.
- **Key symbols:**
  - `QUARTERS` — line **47** (Q1 Jan–Mar, Q2 Apr–Jun, Q3 Jul–Sep, Q4 Oct–Dec)
  - `GED_TIMEOUT_SEC = 30` — line **56**
  - `build_quarter_snapshot()` — line **74**; `build_all_snapshots()` — line **99**
  - `_ged_subprocess_worker()` — line **117** (GED runs in a subprocess so it can be killed on timeout)
  - `compute_graph_edit_distance()` — line **150** — **Graph Edit Distance calculation**
  - `compare_snapshots()` — line **208** — `nx.algorithms.isomorphism.GraphMatcher` at line **248**, GED call at line **252**, Jaccard edge similarity at lines **258–262**
  - `save_isomorphism_outputs()` — line **295** (→ `outputs/sna/isomorphism/snapshot_comparison.csv`)
- **Project section:** Part 3 (quarterly temporal network analysis; Graph Edit Distance).
- **Called by:** `build_graphs.py:124–126`.

### 3.4 `src/sna/resilience.py` — node-removal experiments
- **Purpose:** Random vs targeted node removal on both graphs, measuring connectivity after each removal.
- **Key symbols:**
  - `RANDOM_SEED = 42` — line **44**; `RANDOM_TRIALS = 5` — line **45**
  - `_resilience_metrics()` — line **62** (components, LCC size/fractions, avg path length)
  - `resilience_random()` — line **86** — random removal, **averaged over seeds 42–46**
  - `resilience_targeted()` — line **159** — greedy targeted attack: **re-ranks the remaining nodes and removes the current highest-centrality node at each step (lines 184–187)**
  - `run_resilience(G, name)` — line **224** (runs all three strategies; steps 0–5)
- **Project section:** Part 3 (network resilience and node-removal experiments).
- **Called by:** `build_graphs.py:132–135`.

### 3.5 `src/sna/visualization.py` — matplotlib PNG generation (DISPLAY ONLY)
- **Purpose:** Renders saved PNG images under `outputs/sna/visualizations/`. **No analysis logic — presentation only.**
- **Functions (verified):** `_ensure_dir` 36, `_draw_station_labels` 41, `plot_geographic_map` **51**, `plot_geographic_topology` 86, `plot_correlation_network` 115, `plot_correlation_heatmap` 145, `plot_centrality_comparison` 178, `plot_betweenness_comparison` 209, `plot_communities` 239, `plot_bipartite` 282, `plot_weighted_bipartite` 320, `plot_snapshots` 362, `plot_resilience` **389**, `resilience_dataframe` 440.

### 3.6 `src/sna/__init__.py`
- Package marker; `__all__` lists the 13 SNA modules (lines 9–14). Confirms the SNA package scope.

---

## 4. API LAYER — `backend/main.py` (bridge: files → JSON)

- **Purpose:** Read-only FastAPI server. **It performs no network computation** — it reads the CSVs that `build_graphs.py` saved and returns them as JSON.
- **Helper:** `_read_csv(rel_path)` — line **289** (reads a CSV under `outputs/sna/` → list of dict records).
- **The 9 SNA endpoints (verified, with the file each serves):**

| Line | Endpoint | Handler | Served file(s) under `outputs/sna/` |
|---|---|---|---|
| **304** | `GET /api/sna/overview` | `sna_overview` (305) | `metrics/network_summary.csv` (307) |
| **311** | `GET /api/sna/metrics` | `sna_metrics` (312) | `metrics/combined_node_metrics.csv` (314) |
| **317** | `GET /api/sna/geographic` | `sna_geographic` (318) | `geographic/geographic_nodes.csv` (320), `geographic/geographic_edges.csv` (321) |
| **325** | `GET /api/sna/correlation` | `sna_correlation` (326) | `correlation/correlation_edges.csv` (328) |
| **332** | `GET /api/sna/bipartite` | `sna_bipartite` (333) | `bipartite/bipartite_edges.csv` (335) |
| **339** | `GET /api/sna/bipartite/weighted` | `sna_bipartite_weighted` (340) | `bipartite/weighted_station_summary.csv` (343), `weighted_variable_summary.csv` (344) |
| **348** | `GET /api/sna/communities` | `sna_communities` (349) | `communities/community_assignments.csv` (351) |
| **354** | `GET /api/sna/isomorphism` | `sna_isomorphism` (355) | `isomorphism/snapshot_comparison.csv` (357) |
| **360** | `GET /api/sna/resilience` | `sna_resilience` (361) | geo CSVs (365–367) + corr CSVs (370–372) under `resilience/{geographic,correlation}/` |

- **Static frontend serving (production):** lines **377–380** — mounts `frontend/dist` at `/` if it exists.
- **CORS middleware:** imported at line **15** (`CORSMiddleware`); in dev the Vite proxy makes cross-origin calls unnecessary (see §5).
- **Other endpoints** (`/api/overview`, `/api/sensor`, `/api/evaluation/*`, `/api/rule-*`, `/api/validation`, `/api/review-status`, `/api/live/*` … lines 62–272) belong to the **anomaly-detection / Live Weather** subsystem, not the three parts.

---

## 5. FRONTEND — React (DISPLAY ONLY: renders JSON, computes no analysis)

**Rule of thumb:** no file under `frontend/src/` performs any metric calculation. Python computes; React draws.

### 5.1 Entry & routing
| File | Role | Key lines |
|---|---|---|
| `frontend/src/main.tsx` | ReactDOM entry point | 6–10 (`createRoot(...).render(<Root />)`) |
| `frontend/src/Root.tsx` | Router + lazy-loaded pages | routes **63–73**: `/` Overview, `/stations`, `/construction`, `/metrics`, `/communities`, `/temporal`, `/resilience`, `/sensor-analysis`, `/methodology`, `/live-weather`, `/dashboard` |
| `frontend/vite.config.ts` | Dev server + API proxy | port **5173** (line 13); proxy `'/api' → 'http://127.0.0.1:8000'` (lines **14–16**) |

### 5.2 SNA pages (which page shows which part)
| Page file | Part shown | API calls (verified lines) | Renders |
|---|---|---|---|
| `frontend/src/pages/OverviewPage.tsx` | Part 2 preview | `overview` 64, `geographic` 65 | `<GeoGraph` at **157** |
| `frontend/src/pages/StationsPage.tsx` | Part 2 (geo graph) | `geographic` 56, `overview` 57 | `<GeoGraph` at **159** |
| `frontend/src/pages/ConstructionPage.tsx` | Part 2 (both graphs) | `overview` 73, `geographic` 74, `correlation` 75 | `<GeoGraph` **215**, `<ForceDirectedGraph` **257** |
| `frontend/src/pages/MetricsPage.tsx` | Part 3 (centralities) | `overview` 55, `metrics` 56 | centrality tables/cards |
| `frontend/src/pages/CommunitiesPage.tsx` | Part 3 (communities + bipartite) | `overview` 63, `communities` 64, `bipartite/weighted` 65 | headings: "One Community — All 12 Stations" **133**, "12 Stations × 3 Variables" **180**, "Weighted Station Coverage" **212**, "Variable Nodes" **246** |
| `frontend/src/pages/TemporalPage.tsx` | Part 3 (quarterly + GED) | `isomorphism` **44** | quarterly section h3 **109**, GED section h3 **168** |
| `frontend/src/pages/ResiliencePage.tsx` | Part 3 (resilience) | `resilience` **230** | `STEPS` **53**, `toPoints` **72**, `stepRows` **85**, `headingFor` **97**, `makeDot` **104**, `ProgressionChart` **130**, `selectedStep` state **221**, charts h2 **419** |
| `frontend/src/pages/MethodologyPage.tsx` | methodology text | **no `/api/sna/*` call found (grep-verified)** | static content |
| `frontend/src/pages/LiveWeatherPage.tsx` | *Live subsystem (not a part)* | `geographic` 294 (for map coords) | live map |

### 5.3 Graph-rendering components (display only)
| Component | Role | Key lines |
|---|---|---|
| `frontend/src/components/GeoGraph.tsx` | Canvas **map view** of the geographic graph (real lat/lon positions, edge = kNN link) | `roundedRect` 53, default export **87** |
| `frontend/src/components/ForceDirectedGraph.tsx` | Canvas **force-directed layout** of the correlation graph (positions computed in browser purely for drawing) | `FORCE_ITERATIONS = 1000` **29**, constants 30–34, `pointSegmentDistance` 37, default export **76** |
| `frontend/src/components/NavBar.tsx` | Navigation bar | default export **17** |
| `frontend/src/components/LiveStationMap.tsx` | *Live subsystem map* | default export 118 |

### 5.4 Landing page
- `frontend/src/landing/ActSNA.tsx` — SNA act; fetches **all 9** SNA endpoints at lines **182–193**.
- `frontend/src/landing/Landing.tsx` — uses `<GeoGraph` at line **484**.

---

## 6. IMPLEMENTATION vs DISPLAY — explicit separation

**A. Actual calculation (Python) — quote these when the guide asks "where is it computed?"**
- `src/sna/station_selection.py`, `station_loader.py`, `data_preparation.py`, `build_dataset.py` → Part 1
- `src/sna/graph_builder.py`, `correlation_graph.py`, `bipartite.py`, `build_graphs.py` → Part 2
- `src/sna/network_analysis.py`, `community_detection.py`, `isomorphism.py`, `resilience.py` → Part 3

**B. Bridge, not calculation**
- `backend/main.py` — reads saved CSVs, returns JSON. No algorithm runs here.

**C. Display only**
- `frontend/src/**` (React/TSX) — renders JSON; the force-layout in `ForceDirectedGraph.tsx` is *drawing physics*, not network analysis.
- `src/sna/visualization.py` — matplotlib PNG rendering of already-computed values.
- `app.py` (root) — legacy Streamlit dashboard (different subsystem).

**D. Common trap to avoid in the viva:** `GeoGraph.tsx` does **not** build the kNN graph — `graph_builder.build_geographic_graph()` does; React merely draws the edge list the API returns. Likewise `ForceDirectedGraph.tsx` does **not** compute correlations — `correlation_graph.build_correlation_graph()` does.

---

## 7. ENTRY POINTS (how everything starts)

| What | Command (run from repo root `C:\Users\vidis\Desktop\SkyGuard-AI`) | Verified at |
|---|---|---|
| Backend API | `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` | README.md:104 |
| Frontend (dev, hot reload) | `cd frontend` then `npm run dev` → http://localhost:5173 | README.md:106–107, 110 |
| Frontend (production build) | `cd frontend` then `npm run build` → `frontend/dist`, served by backend at `/` | `backend/main.py:377–380` |
| Phase 2/3 analysis build | `python -m src.sna.build_graphs` | docs/sna_graph_analysis.md:390; `build_graphs.py:169` |
| Phase 1 dataset build | `python -m src.sna.build_dataset` — **code-verified (`build_dataset.py:329`), not documented, not executed** | — |
| Tests | `python -m pytest` → **319 passed** (README's 288 is stale) | verified today |
| Legacy dashboard | `python -m streamlit run app.py` | README.md:117 |

**Runtime flow in dev:** React (5173) → Vite proxy `/api` → FastAPI (8000) → reads `outputs/sna/*.csv` → JSON → React state → canvas/table.

---

## 8. NOT part of the three parts (do not open these for the 3 parts)

These exist in the repo and may confuse you — they belong to the **anomaly-detection** and **Live Weather** subsystems:

- `src/data_loader.py`, `src/data_validation.py`, `src/preprocessing.py`, `src/config.py` — single-station CSV pipeline (`data/skyguard_cleaned_data.csv`), *not* the SNA dataset.
- `src/rule_based_detector.py`, `src/anomaly_injection.py`, `src/isolation_forest_detector.py`, `src/evaluation.py`, `src/reporting.py`, `src/dashboard.py` — detector/evaluation code.
- `backend/live/*` (poller, routes) — Live Weather subsystem.
- `app.py` (root) — legacy Streamlit UI.
- `frontend/src/pages/SensorAnalysisPage.tsx`, `App.tsx`, `dashboard/*` — anomaly-detection UI.
- `Temp/` — scratch scripts; `submission/` — duplicate copy of the repo; `docs/`, `report/`, `research_paper/` — documentation only.
- Note: `src/config.py:74` also defines a `PLAUSIBILITY_LIMITS` — the SNA one is `src/sna/data_preparation.py:35`. Don't mix them.

---

## 9. TESTS (proof the code works)

- Test folder: `tests/` (16 files: 9 original + 7 SNA).
- SNA tests (exactly 7 files, verified by directory listing): `test_sna_data_preparation.py`, `test_sna_geographic_graph.py`, `test_sna_correlation_graph.py`, `test_sna_metrics.py`, `test_sna_bipartite.py`, `test_sna_isomorphism.py`, `test_sna_resilience.py` — they import directly from `src.sna.*` (e.g. `tests/test_sna_bipartite.py:8`). (There is no community-detection test file; community logic is covered indirectly through other suites — unverified which.)
- **Current suite: 319 passed in 61.77 s** (verified today by `python -m pytest`).
- README/docs claim 288 — stale, do not quote it as current.
