# SkyGuard AI — EXECUTION FLOW
### Dataset → Preprocessing → Graph Construction → Network Analysis → API → React Visualization

All steps below were verified by reading the actual source. Line numbers refer to the current working tree.

---

## 0. The one-line overview

```
raw PSV files ──▶ build_dataset (clean+hourly) ──▶ cleaned CSV
                                                      │
                                                      ▼
                                    build_graphs (NetworkX: graphs, metrics,
                                    communities, quarterly+GED, resilience)
                                                      │
                                                      ▼
                                        outputs/sna/** (CSV / GraphML / PNG)
                                                      │
                                                      ▼
                                    backend FastAPI (_read_csv → JSON)
                                                      │  /api/sna/*
                                                      ▼
                                    React pages (fetch → state → canvas/tables)
```

**Key principle:** computation happens *once*, offline, in Python. The backend only *serves files*; React only *draws*.

---

## 1. STAGE 1 — Dataset (Part 1)

**Entry point:** `python -m src.sna.build_dataset`
*(code-verified: `src/sna/build_dataset.py:329` has the `__main__` guard calling `build()` at line 296. NOT documented in docs and NOT executed during this inspection — running it would rewrite outputs.)*

| Step | Where | What happens |
|---|---|---|
| 1.1 Station registry | `src/sna/station_selection.py:19` (`STATION_SELECTION`), `:55` (`_STATION_METADATA`) | Fixed list of 12 GHCNh stations with lat/lon/elevation for 2024 |
| 1.2 Load raw files | `src/sna/station_loader.py` → `load_all_stations()` **:203** (per file: `load_station_file()` **:128**) | Reads 12 pipe-separated PSV files from `data/sna/raw/`; missing sentinel `9999.9` (`:31`) recognised; raw rows never dropped |
| 1.3 Clean & prepare | `src/sna/data_preparation.py` → `prepare_all_stations()` **:357** → `prepare_station_hourly()` **:152** | Plausibility limits (`:35`) and QC screening (`:46`, `_qc_screen_mask` `:140`) applied via `_apply_plausibility` `:128`; every rejection counted in `QCStats` `:84`; observations aggregated to a common **hourly grid by mean (lines 282–323)**; missing values left as NaN (explicit missing-value handling) |
| 1.4 Write outputs | `build_dataset.build()` **:296** | `data/sna/cleaned/skyguard_sna_hourly_2024.csv`, `data/sna/metadata/station_metadata.csv`, plus quality reports in `outputs/sna/data_quality/` (coverage, missing-data, QC summary, provenance) |

**Result entering Stage 2:** one tidy hourly CSV — columns include `time`, `station_id`, `temp`, `rhum`, `pressure(altimeter)`, QC flags — 12 stations × 8760 hours.

---

## 2. STAGE 2 — Graph construction (Part 2)

**Entry point:** `python -m src.sna.build_graphs` (documented: `docs/sna_graph_analysis.md:390`)
**Orchestrator:** `src/sna/build_graphs.py::run()` line **50**

| Step | Line in `build_graphs.py` | Function called | What it does |
|---|---|---|---|
| 2.0 Load cleaned data | 54–58 | `pd.read_csv(CLEANED_PATH)` | reads Stage‑1 output |
| 2.1 Geographic graph | **70** | `graph_builder.build_geographic_graph(cleaned, k=4)` (`graph_builder.py:87`) | pairwise **haversine** distances (`haversine_km` `:40`, matrix `:52`); keep each station's 4 nearest neighbours → undirected graph, edge weight = 1/distance; **returns tuple `(G, dist)`** |
| 2.2 Save geo outputs | 71 | `save_geographic_outputs` (`:152`) | `outputs/sna/geographic/geographic_nodes.csv`, `geographic_edges.csv`, GraphML |
| 2.3 Correlation graph | **83** | `correlation_graph.build_correlation_graph(cleaned)` (`correlation_graph.py:70`) | temperature **anomalies** = hourly temp − station monthly climatology (`compute_temperature_anomalies` `:48`); pairwise **Pearson r** (line **117**); edge if \|r\| > `CORR_THRESHOLD = 0.5` (`:45`) **and** overlap ≥ `MIN_OVERLAP_HOURS = 720` (`:42`); edge written at lines **131–135**; returns `(G, corr_matrix, overlap_matrix)` |
| 2.4 Save corr outputs | 84 | `save_correlation_outputs` (`:148`) | `outputs/sna/correlation/correlation_edges.csv` + matrices |
| 2.5 Bipartite graph | **107** | `bipartite.build_bipartite_graph(cleaned)` (`bipartite.py:44`) | 12 stations × 3 variables; edge = station has valid observations of that variable; weighted summaries (`:143`, `:200`), projections (`:97`, `:107`) saved at lines 108–119 |

**Current saved results (verified):** geographic graph **12 nodes / 32 edges**; correlation graph **12 nodes / 63 edges**; bipartite 12 + 3 nodes.

---

## 3. STAGE 3 — Network analysis (Part 3) — same run of `build_graphs.py`

| Step | `build_graphs.py` line | Function | Calculation |
|---|---|---|---|
| 3.1 Node metrics (both graphs) | 75–76 (geo), 88–89 (corr) | `network_analysis.compute_node_metrics` (`:68`) | NetworkX calls at **73–78**: degree, `degree_centrality`, `betweenness_centrality`, `closeness_centrality`, `clustering`, `pagerank` |
| 3.2 Network summary | 78, 91, 142–148 | `compute_network_summary` (`:94`) | density, avg clustering, components, avg path length → `metrics/network_summary.csv` |
| 3.3 Combined metrics | 151–157 | merge geo+corr | → `metrics/combined_node_metrics.csv` |
| 3.4 Communities | **100** | `community_detection.detect_communities` (`:28`) | `nx.algorithms.community.greedy_modularity_communities` at line **43** on the **correlation** graph → `communities/community_assignments.csv` (save `:78`) |
| 3.5 Quarterly snapshots | **124** | `isomorphism.build_all_snapshots` (`:99`) → `build_quarter_snapshot` (`:74`) | rebuilds the correlation graph independently for Q1–Q4 2024 (`QUARTERS` `:47`) with identical rules |
| 3.6 Graph comparisons + GED | **125** | `isomorphism.compare_snapshots` (`:208`) | isomorphism test via `GraphMatcher` (**:248**), **GED via `compute_graph_edit_distance` (`:150`)** called at **:252** (subprocess with 30 s timeout, worker `:117`), edge-set Jaccard **:258–262** → `isomorphism/snapshot_comparison.csv` (save `:295`) |
| 3.7 Resilience | **132–133** | `resilience.run_resilience` (`:224`) | per graph: random removal (`resilience_random` `:86`, seeds 42–46 averaged, `RANDOM_SEED` `:44`), targeted-degree & targeted-betweenness (`resilience_targeted` `:159`, greedy **re-rank each step** `:184–187`), metrics per step via `_resilience_metrics` (`:62`); steps **0–5**; saved at 134–135 |
| 3.8 PNGs (display) | 72–73, 85–86, 94–95, 102, 109, 113, 127, 136–137 | `visualization.plot_*` | matplotlib images in `outputs/sna/visualizations/` — **presentation only** |

**Current saved results (verified):** quarterly edges **Q1=65, Q2=59, Q3=47, Q4=49**; GED pairs **Q1‑Q2=6, Q1‑Q3=18, Q1‑Q4=16, Q2‑Q3=12, Q2‑Q4=16, Q3‑Q4=20**; **1 community** containing all 12 stations; resilience rows at steps 0–5 with fraction **1.0 at step 0**.

---

## 4. STAGE 4 — Backend API (bridge)

**Entry point:** `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` (README.md:104)

```
HTTP GET /api/sna/<x>
        │
        ▼
backend/main.py endpoint function (lines 304–361)
        │  calls _read_csv(rel_path)   ← line 289
        ▼
reads a pre-computed CSV under outputs/sna/…
        │
        ▼
returns JSON  { "nodes": [...], "edges": [...] }
```

- **No NetworkX call happens in the backend.** It is a read-only file server (`backend/main.py:1–4` docstring says exactly that).
- Endpoint → file mapping: see `CODE_MAPPING.md` §4 (9 endpoints, lines 304–374).
- Production: if `frontend/dist` exists it is mounted at `/` (`backend/main.py:377–380`), so one process serves UI + API.

---

## 5. STAGE 5 — React frontend (display)

**Entry point:** `cd frontend && npm run dev` → http://localhost:5173 (README.md:106–110)

| Step | Where | What happens |
|---|---|---|
| 5.1 Boot | `frontend/src/main.tsx:6–10` → `Root.tsx` | mounts router; routes at `Root.tsx:63–73` |
| 5.2 Proxy | `frontend/vite.config.ts:14–16` | dev server forwards `/api/*` to `http://127.0.0.1:8000` — this is how frontend and backend communicate |
| 5.3 Fetch | each page's `useEffect` (e.g. `ConstructionPage.tsx:73–75`, `MetricsPage.tsx:55–56`, `TemporalPage.tsx:44`, `ResiliencePage.tsx:230`) | `fetch('/api/sna/…')` → `res.json()` → `setState` |
| 5.4 Render | components | `<GeoGraph>` (`GeoGraph.tsx:87`) draws the map view from node/edge JSON; `<ForceDirectedGraph>` (`ForceDirectedGraph.tsx:76`, 1000 iterations at `:29`) lays out the correlation graph; tables/cards render metrics; `ProgressionChart` (`ResiliencePage.tsx:130`) plots resilience curves |
| 5.5 Interaction | e.g. `ResiliencePage.tsx:221` | user selects step (default 5); `toPoints`/`stepRows` (`:72`/`:85`) slice the *same* API data for chart + cards — no new computation server-side |

**Browser request chain (dev):**
`React fetch('/api/sna/metrics')` → Vite (5173) proxy → uvicorn (8000) → `outputs/sna/metrics/combined_node_metrics.csv` → JSON → React state → rendered table.

---

## 6. End-to-end trace for each requirement (quick lookup)

| Requirement | Stage | Exact function (file:line) |
|---|---|---|
| Load station dataset | 1.2 | `station_loader.load_all_stations` — `station_loader.py:203` (single file: `load_station_file` `:128`) |
| Clean/prepare observations | 1.3 | `data_preparation.prepare_station_hourly` — `data_preparation.py:152` (hourly mean 282–323); all stations: `prepare_all_stations` `:357` |
| Geographic distances | 2.1 | `graph_builder.haversine_km` `:40`, `build_distance_matrix` `:52` |
| kNN graph | 2.1 | `graph_builder.build_geographic_graph` `:87` (k=4) |
| Temperature correlations | 2.3 | `correlation_graph.compute_temperature_anomalies` `:48`; Pearson r at `correlation_graph.py:117` inside `build_correlation_graph` `:70` |
| Correlation graph | 2.3 | `correlation_graph.build_correlation_graph` `:70` (edge add 131–135) |
| Centralities | 3.1 | `network_analysis.compute_node_metrics` `:68` (NetworkX calls 73–78) |
| Communities | 3.4 | `community_detection.detect_communities` `:28` (call at 43) |
| Bipartite network | 2.5 | `bipartite.build_bipartite_graph` `:44` (+ projections `:97`/`:107`) |
| Quarterly graphs + GED | 3.5–3.6 | `isomorphism.build_all_snapshots` `:99`; `compute_graph_edit_distance` `:150`; `compare_snapshots` `:208` |
| Resilience experiments | 3.7 | `resilience.run_resilience` `:224` (random `:86`, targeted `:159`) |
| API endpoints | 4 | `backend/main.py:304–374` (`_read_csv` `:289`) |
| React display | 5 | pages `frontend/src/pages/*` + `GeoGraph.tsx:87`, `ForceDirectedGraph.tsx:76` |

---

## 7. Reproducing the whole pipeline (safe order)

```powershell
# from C:\Users\vidis\Desktop\SkyGuard-AI

# 1) (Only if dataset must be rebuilt — rewrites outputs/sna/data_quality + data/sna/cleaned)
python -m src.sna.build_dataset      # code-verified; not executed in this inspection

# 2) Build all graphs + analysis outputs (documented command)
python -m src.sna.build_graphs

# 3) Tests
python -m pytest                      # 319 passed (verified today)

# 4) Backend
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# 5) Frontend (new terminal)
cd frontend
npm run dev                           # http://localhost:5173
```

Each command only overwrites its own outputs; none modifies `data/skyguard_cleaned_data.csv` (README.md:123–124).
