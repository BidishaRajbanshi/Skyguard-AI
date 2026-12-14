# SkyGuard AI - Intelligent Anomaly Detection for AWS Sensor Data

SkyGuard AI is a third-year engineering mini-project that screens hourly
temperature, relative-humidity, and pressure-related observations from an
automatic weather station (AWS) for unusual behaviour. It compares two
approaches - a transparent rule-based quality-control (QC) detector and an
unsupervised Isolation Forest - and evaluates them honestly against synthetic
faults injected into a held-out test period.

A separate Social Network Analysis (SNA) extension analyses a 12-station South
Indian weather network (NOAA GHCNh), constructing geographic and correlation
graphs, computing centrality metrics, detecting communities, analysing bipartite
station-variable relationships, examining quarterly snapshots with graph edit
distance, and running simulated network resilience experiments.

**No synthetic-fault result is claimed as real-world AWS accuracy.** Flags are
screening candidates for review, not confirmed sensor faults.

## Project tree

```
SkyGuard-AI/
  app.py                          Streamlit dashboard (Stage 7)
  backend/main.py                 FastAPI backend (original + 9 SNA API endpoints)
  requirements.txt
  data/skyguard_cleaned_data.csv   pristine source (8,784 hourly rows, 2024)
  data/sna/                        SNA raw and cleaned data
  src/
    config.py                     all thresholds + field metadata (pres UNCONFIRMED)
    data_loader.py                safe CSV loading
    data_validation.py            Stage 2 validation + gap detection
    rule_based_detector.py         Stage 3 rules
    anomaly_injection.py          Stage 4 synthetic faults + labels
    preprocessing.py              Stage 5 feature pipeline (train-only fit)
    isolation_forest_detector.py  Stage 5 model
    evaluation.py                 Stage 6 evaluation (timestamp+variable alignment)
    reporting.py                  Stage 6 CSV/JSON/PNG writers
    dashboard.py                  Stage 7 read-only helpers
    sna/                          SNA Python modules (build_graphs, correlation_graph, etc.)
  scripts/generate_preliminary_plots.py
  frontend/                       React/Vite SPA
    src/landing/ActSNA.tsx        SNA component (8 sections)
    vite.config.ts                Vite config with /api proxy
  docs/                           proposal, data description, reports, literature review
  tests/                          288 tests (pytest: 211 original + 77 SNA)
  outputs/                        generated artifacts (gitignored; regenerate locally)
  outputs/sna/                    SNA outputs (GraphML, CSVs, PNGs)
```

## Environment (Windows, Python 3.13.3)

```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

No Docker, no Ubuntu, no Linux-only commands are used.

## Run the pipeline (Windows PowerShell)

Run these from the project folder, in this order, the first time:

```powershell
# Stage 2 - data validation (writes outputs/validation_report.json)
python -m src.data_validation

# Stage 3 - rule-based detector (writes outputs/rule_based_*.csv/.json)
python -m src.rule_based_detector

# Stage 4 - synthetic fault injection (writes outputs/synthetic/*)
python -m src.anomaly_injection

# Stage 5 - Isolation Forest (trains on pristine Jan-Jun, writes outputs/isolation_forest/*)
python -m src.isolation_forest_detector

# Stage 6 - evaluation (writes outputs/evaluation/*)
python -m src.evaluation

## Run the premium dashboard (React + FastAPI)

```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Then open http://localhost:8000 in your browser. The FastAPI backend serves the
built React frontend from `frontend/dist/` and exposes read-only JSON
endpoints under `/api/*`.

To rebuild the frontend after editing `frontend/src/`:

```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI\frontend
npm run build
cd ..
```

For live frontend development with hot reload:

```powershell
# terminal 1
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
# terminal 2
cd frontend
npm run dev
```

Then open http://localhost:5173 (Vite proxies `/api` to the backend).

## Legacy Streamlit dashboard

The original Streamlit app is still available:

```powershell
python -m streamlit run app.py
```

It is kept for compatibility but the React app is the primary, premium UI.
```

Re-running any command overwrites only its own outputs. None of these
commands modifies `data/skyguard_cleaned_data.csv`.

## Tests

```powershell
python -m pytest -v
```

Latest verified result: **288 passed** (211 original + 77 SNA) in ~87 s
(Python 3.13.3, Windows 11).

## Reproducing the reported experiment without destroying artifacts

1. Confirm the cleaned dataset hash:
   `8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b`
2. Re-run stages 2-6 in order (commands above). Each stage reads the pristine
   CSV and the previous stage's outputs and writes only its own folder.
3. Re-run `python -m pytest -v` to confirm 288 passed.

The model (`outputs/isolation_forest/isolation_forest_model.joblib`) is loaded,
not retrained, by Stage 6 and the dashboard.

## SNA Extension

The SNA extension analyses a 12-station South Indian weather network sourced from
NOAA GHCNh. It is isolated under `src/sna/`, `data/sna/`, `outputs/sna/` and
`tests/`; no existing SkyGuard AI file was modified.

### SNA API Endpoints (read-only, from `outputs/sna/`)

| Endpoint | Source |
|---|---|
| `/api/sna/overview` | `outputs/sna/metrics/network_summary.csv` |
| `/api/sna/metrics` | `outputs/sna/metrics/combined_node_metrics.csv` |
| `/api/sna/geographic` | `outputs/sna/geographic/geographic_nodes.csv`, `geographic_edges.csv` |
| `/api/sna/correlation` | `outputs/sna/correlation/correlation_edges.csv` |
| `/api/sna/bipartite` | `outputs/sna/bipartite/bipartite_edges.csv` |
| `/api/sna/bipartite/weighted` | `outputs/sna/bipartite/weighted_station_summary.csv`, `weighted_variable_summary.csv` |
| `/api/sna/communities` | `outputs/sna/communities/community_assignments.csv` |
| `/api/sna/isomorphism` | `outputs/sna/isomorphism/snapshot_comparison.csv` |
| `/api/sna/resilience` | `outputs/sna/resilience/geographic/`, `correlation/` |

All 9 endpoints return HTTP 200 and are verified through both direct backend
requests and the Vite dev-server proxy.

### SNA Results (verified)

- 12 stations, 32 geographic edges, 63 correlation edges
- Quarterly edges: Q1=65, Q2=59, Q3=47, Q4=49
- Graph edit distance: Q1-Q2=6, Q1-Q3=18, Q1-Q4=16, Q2-Q3=12, Q2-Q4=16, Q3-Q4=20
- Communities: 1 (all 12 stations at |r| > 0.5 threshold)


## Output files

- `outputs/validation_report.json` - Stage 2 validation (missing/duplicate/gap/plausibility).
- `outputs/rule_based_anomalies.csv` - 287 rule records, 265 flagged rows.
- `outputs/rule_based_summary.json`, `outputs/rule_based_thresholds.json`.
- `outputs/synthetic/injected_data.csv`, `outputs/synthetic/ground_truth_labels.csv`,
  `outputs/synthetic/injection_manifest.json` - 26 fault events, 136 affected rows, 6 removed.
- `outputs/isolation_forest/predictions.csv` - 4,416 scored test-half rows.
- `outputs/isolation_forest/split_summary.json` - chronological split.
- `outputs/evaluation/overall_metrics.csv`, `outputs/evaluation/per_fault_type_metrics.csv`,
  `outputs/evaluation/confusion_matrices.json`, `outputs/evaluation/prediction_comparison.csv`,
  `outputs/evaluation/evaluation_summary.json`, `outputs/evaluation/evaluation_methodology.md`,
  plus PNG plots.

## Known limitations

- `pres` units and provenance are UNCONFIRMED (see `src/config.py` `FIELD_METADATA`).
- Rule-based flatline threshold is 12 h while injected flatlines last 6-9 h,
  so those faults are missed by design.
- Contamination = 0.01 sets a training-period threshold; it does not guarantee
  1 % of held-out rows are flagged.
- Synthetic-fault metrics are controlled-test results, not real-world AWS
  performance. Per-type samples such as `spike_up` (n = 1) are not conclusive.
- No browser-based visual testing of the dashboard was performed beyond a
  successful `streamlit run` HTTP 200 smoke test.

## Dashboard score convention

The Isolation Forest uses scikit-learn's `score_samples()`: lower raw score =
more anomalous. The dashboard shows `anomaly_score = -raw_score`, so **higher
= more anomalous**. Flagged rows are those with `anomaly_score > 0.6286`
(the saved model's threshold). The score is not a probability. Review status
is stored separately in outputs/review_status.csv (created on demand) and never touches the
dataset or model predictions.

## Documentation

See `docs/` for:
- `project_proposal.md` - Project proposal
- `final_analytical_report.md` - Final analytical report
- `skyguard_ai_project_report.docx` / `.pdf` - Complete academic project report
- `sna_literature_review.md` - Literature review (23 verified sources, 2023-2026)
- `sna_graph_analysis.md` - SNA analysis documentation
- `network_data_description.md` - SNA data description
- `preliminary_analysis_report.md` - Preliminary analysis report
- `rubric_compliance_matrix.md` - Rubric compliance matrix
- `rubric_scope_gap.md` - Graph-network scope gap statement
- `sna_phase4_implementation.md` - SNA Phase 4 implementation summary
