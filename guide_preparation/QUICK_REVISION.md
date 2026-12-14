# SkyGuard AI — QUICK REVISION SHEET
### One page: which file to open for each project section

**Open this when the guide says "show me where X is".** All line numbers verified against the current tree.
Test suite today: **319 passed** (README's "288" is stale).

---

## PART 1 — Dataset Collection & Preprocessing

| Guide asks… | Open this file | Go to line |
|---|---|---|
| Which 12 stations / their coordinates | `src/sna/station_selection.py` | list **19**, metadata **55**, `get_all_stations` **89** |
| Loading the station dataset (raw PSV) | `src/sna/station_loader.py` | `load_all_stations` **203**, `load_station_file` **128**, sentinel `9999.9` **31** |
| Cleaning / missing values / QC | `src/sna/data_preparation.py` | `prepare_station_hourly` **152**, limits **35**, QC codes **46**, `QCStats` **84**, hourly mean **282–323**, `prepare_all_stations` **357** |
| Dataset build entry point | `src/sna/build_dataset.py` | `build()` **296**, `__main__` **329** (`python -m src.sna.build_dataset` — code-verified, not executed) |
| The actual dataset files | `data/sna/raw/*.psv` (12) → `data/sna/cleaned/skyguard_sna_hourly_2024.csv`, `data/sna/metadata/station_metadata.csv` | quality reports: `outputs/sna/data_quality/` |

## PART 2 — Network Construction & Modelling

| Guide asks… | Open this file | Go to line |
|---|---|---|
| Geographic distance (haversine) | `src/sna/graph_builder.py` | `haversine_km` **40**, `build_distance_matrix` **52** |
| kNN geographic graph | `src/sna/graph_builder.py` | `build_geographic_graph` **87** (k=4; returns `(G, dist)`), called at `build_graphs.py:70` |
| Temperature anomalies + Pearson r | `src/sna/correlation_graph.py` | anomalies **48**, **Pearson 117**, thresholds **42/45** |
| Correlation graph | `src/sna/correlation_graph.py` | `build_correlation_graph` **70** (edge add **131–135**), called at `build_graphs.py:83` |
| Bipartite network | `src/sna/bipartite.py` | `build_bipartite_graph` **44**, projections **97/107**, weighted **143/200** |
| Graph creation with NetworkX (orchestration) | `src/sna/build_graphs.py` | `run()` **50** (geo 70, corr 83, bipartite 107), `__main__` **169** |
| Result numbers | — | geo **32 edges**, corr **63 edges**, 12 nodes each (in `outputs/sna/geographic|correlation/`) |

## PART 3 — Analysis, Evaluation & Visualization

| Guide asks… | Open this file | Go to line |
|---|---|---|
| Degree / betweenness / closeness / clustering / density | `src/sna/network_analysis.py` | `compute_node_metrics` **68** (NetworkX calls **73–78**), `compute_network_summary` **94**, `metrics_dataframe` **136** |
| Community detection | `src/sna/community_detection.py` | `detect_communities` **28** (`greedy_modularity_communities` **43**), save **78** |
| Quarterly temporal graphs | `src/sna/isomorphism.py` | `QUARTERS` **47**, `build_quarter_snapshot` **74**, `build_all_snapshots` **99** |
| Graph Edit Distance | `src/sna/isomorphism.py` | `compute_graph_edit_distance` **150**, timeout **56**, worker **117**, `compare_snapshots` **208** (matcher **248**, GED call **252**, Jaccard **258–262**) |
| Resilience / node removal | `src/sna/resilience.py` | `run_resilience` **224**, random **86** (seeds 42–46), targeted **159** (re-rank **184–187**), metrics **62** |
| Python chart images (PNG) | `src/sna/visualization.py` | `plot_geographic_map` **51**, `plot_resilience` **389** (display only) |
| API endpoints | `backend/main.py` | **304–374** (9 endpoints), `_read_csv` **289**, static mount **377–380** |
| React pages (display only) | `frontend/src/pages/` | Overview 64–65 · Stations 56–57 · Construction 73–75 · Metrics **55–56** · Communities **63–65** · Temporal **44** · Resilience **230** |
| Graph drawing components | `frontend/src/components/` | `GeoGraph.tsx` **87** (map), `ForceDirectedGraph.tsx` **76** (force layout, 1000 iters at 29) |
| Routes | `frontend/src/Root.tsx` | **63–73** |
| Frontend→backend wiring | `frontend/vite.config.ts` | proxy `/api` → `127.0.0.1:8000`, lines **14–16** |

---

## Commands (run from repo root)

```powershell
python -m src.sna.build_dataset     # Part 1 build (code-verified at build_dataset.py:329; NOT executed in inspection)
python -m src.sna.build_graphs       # Parts 2+3 build (documented: docs/sna_graph_analysis.md:390)
python -m pytest                     # 319 passed (verified today)
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000   # backend
cd frontend; npm run dev             # frontend → http://localhost:5173
```

## Numbers to remember (current verified outputs)

- 12 stations · geo graph **32 edges** (k=4) · correlation graph **63 edges** (|r|>0.5, ≥720 h overlap)
- Quarterly edges: **Q1 65, Q2 59, Q3 47, Q4 49**
- GED: **Q1‑Q2 6 · Q1‑Q3 18 · Q1‑Q4 16 · Q2‑Q3 12 · Q2‑Q4 16 · Q3‑Q4 20**
- Communities: **1** (all 12 stations, greedy modularity on correlation graph)
- Resilience: steps **0–5**, step 0 fraction **1.0**, random seeds **42–46** averaged, GED timeout **30 s**
- Tests: **319 passed** · backend port **8000** · frontend port **5173**

## Do NOT open (different subsystems)

`src/data_loader.py`, `src/preprocessing.py`, `src/data_validation.py`, `src/config.py`, `src/rule_based_detector.py`, `src/isolation_forest_detector.py`, `src/evaluation.py`, `src/dashboard.py`, root `app.py` (Streamlit), `backend/live/*`, `frontend/src/pages/SensorAnalysisPage.tsx`, `Temp/`, `submission/` — these belong to the anomaly-detection / Live-Weather / legacy parts, not your three SNA parts.

## Three honest caveats

1. README/docs say **288 tests** — stale; actual **319** (verified today).
2. `python -m src.sna.build_dataset` exists in code (`:329`) but is **not documented and was not executed** (it rewrites outputs).
3. `build_geographic_graph` is annotated `-> nx.Graph` but **actually returns `(G, dist)`** — say "returns a tuple" if asked.
