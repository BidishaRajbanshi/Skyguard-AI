# SkyGuard AI — GUIDE Q & A
### Likely viva questions with short, technically correct answers

Answers use the **actual current implementation** (verified by reading source). Line numbers match the working tree. Numbers quoted are from the current saved outputs / test run.

---

## A. Big-picture questions

**Q1. How is your project organised? Which code belongs to which part?**
The SNA subsystem is `src/sna/` (13 modules) + `data/sna/` (inputs) + `outputs/sna/` (results). Part 1 (data) = `station_selection.py`, `station_loader.py`, `data_preparation.py`, `build_dataset.py`. Part 2 (graphs) = `graph_builder.py`, `correlation_graph.py`, `bipartite.py`, orchestrated by `build_graphs.py`. Part 3 (analysis) = `network_analysis.py`, `community_detection.py`, `isomorphism.py`, `resilience.py`. `backend/main.py` serves results over HTTP; `frontend/src/` renders them. The rest of the repo (anomaly detection, Live Weather, Streamlit `app.py`) is a separate subsystem.

**Q2. What is the end-to-end execution flow?**
Raw 12 PSV files → `python -m src.sna.build_dataset` (clean → hourly grid → `data/sna/cleaned/skyguard_sna_hourly_2024.csv`) → `python -m src.sna.build_graphs` (build both graphs, compute metrics, communities, quarterly GED, resilience → CSVs under `outputs/sna/`) → FastAPI `python -m uvicorn backend.main:app` reads those CSVs → React (`npm run dev`, port 5173) fetches `/api/sna/*` and draws. Python computes once offline; backend and frontend only serve and display.

**Q3. Which commands start everything?**
Backend: `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`. Frontend: `cd frontend && npm run dev` → http://localhost:5173. Analysis build: `python -m src.sna.build_graphs`. Tests: `python -m pytest` (currently **319 passed**; README's 288 is stale). Legacy UI: `python -m streamlit run app.py`.

---

## B. NetworkX questions

**Q4. Where is NetworkX used?**
All graph work: `graph_builder.py` (graph creation, `nx.write_graphml`), `correlation_graph.py` (graph creation), `network_analysis.py` (centrality/clustering/pagerank calls at lines 73–78), `community_detection.py` (`greedy_modularity_communities`, line 43), `bipartite.py` (bipartite graph + projections), `isomorphism.py` (`GraphMatcher` line 248, graph edit distance), `resilience.py` (components/path lengths after node removal). NetworkX version pinned in `requirements.txt` (per docs: `networkx==3.7`, `docs/sna_graph_analysis.md:383`).

**Q5. Where is the geographical graph constructed?**
`src/sna/graph_builder.py::build_geographic_graph()` line **87**, called from `build_graphs.py:70`. It computes haversine distances (`haversine_km` line 40, matrix line 52) and keeps each station's **k = 4** nearest neighbours; undirected, no self-loops, edge weight = 1/distance. Note the function is annotated `-> nx.Graph` but actually returns a tuple `(G, dist)` — the call site unpacks both.

**Q6. Why k = 4, and why haversine?**
k = 4 guarantees every station has at least four neighbours while avoiding long edges to meteorologically unrelated stations (documented in `graph_builder.py:11–13`). Haversine gives great-circle distance; all station pairs are < 600 km apart within India, so it is accurate enough (documented at `graph_builder.py:9–10`). Result: **32 edges** among 12 stations.

**Q7. Where is the correlation calculated?**
`src/sna/correlation_graph.py::build_correlation_graph()` line **70**; the **Pearson correlation is computed at line 117**, and an edge is added at lines **131–135** only if |r| > 0.5 (`CORR_THRESHOLD`, line 45) **and** the pair has ≥ 720 overlapping valid hours (`MIN_OVERLAP_HOURS`, line 42). Correlations are computed on **temperature anomalies** (hourly temp − station's monthly mean), produced by `compute_temperature_anomalies()` line 48, so shared seasonality doesn't inflate correlation. Current result: **63 edges**.

**Q8. What is a temperature anomaly and why use it instead of raw temperature?**
An anomaly = observed hourly temperature − that station's 2024 monthly-mean climatology (`correlation_graph.py:48`). Raw temperatures of two nearby stations both follow the annual cycle and would correlate strongly even if their day-to-day weather is unrelated. Anomalies remove that seasonal cycle so edges reflect co-variation of actual weather.

---

## C. Part 1 questions

**Q9. How do you load the station dataset?**
`src/sna/station_loader.py::load_all_stations()` line **203** loads all 12 GHCNh PSV files from `data/sna/raw/` (per-file `load_station_file()` line 128). It recognises NOAA's missing sentinel `9999.9` (`MISSING_SENTINEL`, line 31) and never drops raw rows — suspect QC rows are kept and reported later. Station list and coordinates come from `station_selection.py` (`STATION_SELECTION` line 19, `_STATION_METADATA` line 55).

**Q10. How are missing values handled?**
Three layers in `data_preparation.py`: (1) sentinel `9999.9` → NaN in `station_loader.py:31`; (2) plausibility range checks (`PLAUSIBILITY_LIMITS` line 35, `_apply_plausibility` line 128) push out-of-range values to NaN; (3) suspect QC codes (`SCREEN_QC_CODES` line 46, `_qc_screen_mask` line 140) are screened to NaN. Every rejection is counted in `QCStats` (line 84) and written to `outputs/sna/data_quality/missing_data_report.csv` and `qc_summary.csv` — nothing is silently discarded.

**Q11. How do you get a common time grid across stations?**
`prepare_station_hourly()` (`data_preparation.py:152`) aggregates each station's irregular observations onto an hourly grid using the **hourly mean (lines 282–323)**; `prepare_all_stations()` (line 357) does this for all 12 stations, producing `data/sna/cleaned/skyguard_sna_hourly_2024.csv`.

**Q12. Where do the station coordinates come from?**
`src/sna/station_selection.py::_STATION_METADATA` line **55** — lat/lon/elevation for the 12 stations, taken from the official NOAA GHCNh station list (docstring lines 3–7), verified in Phase 0. They are written to `data/sna/metadata/station_metadata.csv` by `build_dataset.build()` (line 296).

---

## D. Part 3 questions

**Q13. Where are centrality values calculated?**
`src/sna/network_analysis.py::compute_node_metrics()` line **68**; the NetworkX calls are at lines **73–78**: degree, `nx.degree_centrality`, `nx.betweenness_centrality`, `nx.closeness_centrality`, `nx.clustering`, `nx.pagerank`. Network-level values (density, average clustering, components, average path length) come from `compute_network_summary()` line 94. Results land in `outputs/sna/metrics/` and reach the browser via `/api/sna/metrics`.

**Q14. What do the centralities mean for a weather network?**
(Docstring `network_analysis.py:7–25`.) Degree centrality = how many neighbours/correlated partners a station has. Betweenness = how often a station lies on shortest paths — a geographic "bridge". Closeness = average inverse distance to all others. Clustering = fraction of a station's neighbours that are themselves connected. Explicitly: **centrality ≠ meteorological importance** — it describes network structure only.

**Q15. Where is community detection implemented?**
`src/sna/community_detection.py::detect_communities()` line **28**; NetworkX `greedy_modularity_communities` is called at line **43** (greedy modularity optimisation, Louvain-like, resolution 1.0) — applied to the **correlation** graph (`build_graphs.py:100`). Output: `outputs/sna/communities/community_assignments.csv`. Current result: **one community containing all 12 stations** — reported honestly rather than tuning resolution to force splits.

**Q16. Where are the quarterly graphs and Graph Edit Distance calculated?**
`src/sna/isomorphism.py`: `build_all_snapshots()` line **99** builds four quarterly correlation graphs (Q1 Jan–Mar … Q4 Oct–Dec, `QUARTERS` line 47) with the same rules as the full-year graph. `compare_snapshots()` line **208** tests isomorphism (`GraphMatcher`, line 248) and computes **GED via `compute_graph_edit_distance()` line 150** (called at line 252). GED runs in a subprocess with a **30 s timeout** (`GED_TIMEOUT_SEC` line 56, worker line 117) because GED is exponential in the worst case; on timeout the result is recorded as None and edge-set Jaccard (lines 258–262) is kept as the fallback measure. Current GED values: Q1‑Q2 **6**, Q1‑Q3 **18**, Q1‑Q4 **16**, Q2‑Q3 **12**, Q2‑Q4 **16**, Q3‑Q4 **20**.

**Q17. Where is resilience testing implemented?**
`src/sna/resilience.py::run_resilience()` line **224** runs three strategies on each graph over steps 0–5: random removal (`resilience_random()` line **86**, reproducible `RANDOM_SEED = 42`, 5 trials seeds 42–46 averaged), targeted-degree and targeted-betweenness (`resilience_targeted()` line **159**). Targeted removal is **greedy**: after every removal the remaining nodes are re-ranked and the current highest-centrality node is removed (lines 184–187) — not a single static ranking. Metrics per step (`_resilience_metrics()` line 62): components, largest connected component size and fractions of original/remaining nodes, average shortest path length. Step 0 is the untouched graph (fraction 1.0). It is a **simulation**, not real station failures (docstring lines 25–26).

**Q18. What does "bipartite" mean in your project?**
A graph with two node sets and edges only *between* sets: 12 stations × 3 variables (temperature, relative humidity, altimeter pressure) in `bipartite.py::build_bipartite_graph()` line 44; an edge exists when a station has valid observations of that variable (attributes: count, coverage %). Projections onto stations (line 97) and variables (line 107) plus weighted coverage summaries (lines 143, 200) are also computed.

---

## E. Architecture questions

**Q19. How do the frontend and backend communicate?**
React pages call `fetch('/api/sna/…')` (e.g. `MetricsPage.tsx:55–56`, `ResiliencePage.tsx:230`). In development, the **Vite dev server proxies** `/api` to `http://127.0.0.1:8000` (`frontend/vite.config.ts:14–16`), so the browser only talks to port 5173. FastAPI (port 8000) handles the request in `backend/main.py` (endpoints at lines 304–361), reads the matching CSV under `outputs/sna/` with `_read_csv()` (line 289), and returns JSON. Pages store the JSON in React state and render it. In production, `npm run build` creates `frontend/dist`, which FastAPI mounts at `/` (`backend/main.py:377–380`).

**Q20. Does the backend recompute any analysis?**
No. `backend/main.py`'s docstring (lines 1–4) states it is read-only: it serves saved artifacts and computed summaries and duplicates no logic. All NetworkX computation happens offline in `src/sna/` when `build_graphs.py` runs. This keeps the API fast and guarantees the numbers shown match the saved experiment outputs.

**Q21. Which files are "calculation" and which are "display"? Do React components compute anything?**
Calculation: all `src/sna/*.py` modules except `visualization.py`. Display: `frontend/src/**` (React draws JSON — `GeoGraph.tsx` line 87 and `ForceDirectedGraph.tsx` line 76 only render the edge lists the API returns; the force layout at `ForceDirectedGraph.tsx:29` is drawing physics, not network analysis), and `src/sna/visualization.py` (matplotlib PNGs, e.g. `plot_geographic_map` line 51). The backend is a bridge, not a calculator. If asked "does React compute centrality?" — no; it comes precomputed in `combined_node_metrics.csv`.

**Q22. How do you know the code is correct? What tests do you have?**
`python -m pytest` — **319 tests pass** (verified in this session, 61.77 s). `tests/` contains 16 files: 9 for the original pipeline and 7 SNA suites (`test_sna_data_preparation`, `test_sna_geographic_graph`, `test_sna_correlation_graph`, `test_sna_metrics`, `test_sna_bipartite`, `test_sna_isomorphism`, `test_sna_resilience`) importing directly from `src.sna.*`. They check things like perfect-correlation recovery, minimum-overlap enforcement, bipartite set structure, GED on known graph pairs, and resilience invariants. Note: README's "288 tests" is a stale figure.

**Q23. What are the limitations you should admit?**
- Pearson r captures only linear dependence and is sensitive to outliers (`correlation_graph.py:17–19`).
- Fixed threshold |r| > 0.5 and 720-hour overlap are documented choices, not tuned optima.
- 12 stations is a small network; one detected community reflects that (no resolution tuning — `community_detection.py:9`).
- GED is exponential; 30 s timeout with None + Jaccard fallback (`isomorphism.py:21–25`).
- Resilience is a simulation with fixed seeds, not observed failures (`resilience.py:25–26`).
- Centrality ≠ meteorological importance (`network_analysis.py:9–11`).

---

## F. Quick-fire "where is…?" (one-liners)

| Asked | Answer |
|---|---|
| Haversine distance | `src/sna/graph_builder.py:40` |
| kNN graph | `src/sna/graph_builder.py:87` (k=4, called at `build_graphs.py:70`) |
| Pearson correlation | `src/sna/correlation_graph.py:117` (in `build_correlation_graph` `:70`) |
| Degree/betweenness/closeness | `src/sna/network_analysis.py:68` (calls 73–78) |
| Community detection | `src/sna/community_detection.py:28` (call at 43) |
| Graph Edit Distance | `src/sna/isomorphism.py:150` (invoked from `compare_snapshots` `:208`, call at 252) |
| Quarterly snapshots | `src/sna/isomorphism.py:99` (`QUARTERS` `:47`) |
| Resilience experiments | `src/sna/resilience.py:224` (random `:86`, targeted `:159`) |
| Bipartite construction | `src/sna/bipartite.py:44` |
| Cleaning / hourly prep | `src/sna/data_preparation.py:152` (aggregation 282–323) |
| Loading raw station files | `src/sna/station_loader.py:203` |
| API endpoints | `backend/main.py:304–374` (`_read_csv` `:289`) |
| React graph drawing | `frontend/src/components/GeoGraph.tsx:87`, `ForceDirectedGraph.tsx:76` |
| Route table | `frontend/src/Root.tsx:63–73` |
| API proxy | `frontend/vite.config.ts:14–16` |
