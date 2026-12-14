# Project Proposal Document - SkyGuard AI

**Project title:** SkyGuard AI: Intelligent Real-Time Anomaly Detection System for
Temperature, Pressure, and Humidity Sensors in Automatic Weather Stations.

**Status:** Complete implementation through Stage 7 (React/Vite dashboard) plus
SNA (Social Network Analysis) extension. All counts and metrics below are
verified against saved artifacts in `outputs/`. Test suite: 288 passed
(211 original + 77 SNA).

## 1. Problem statement

Automatic weather stations (AWS) produce continuous hourly streams of sensor
readings. A single faulty sensor (stuck value, spike, drift, missing block, or
communication gap) can corrupt downstream weather products and decisions, but
the station usually has no labelled record of when a sensor actually failed.
SkyGuard AI screens these streams and ranks observations as anomaly candidates
so an operator can review them, without claiming that any flag is a confirmed
fault.

A separate SNA extension adds multi-station weather network analysis for a
12-station South Indian network sourced from NOAA GHCNh, addressing
graph-network requirements (centrality, community detection, resilience) that
are undefined for a single station.

## 2. Objectives

1. Load and validate hourly AWS observations safely (no silent row deletion).
2. Screen observations with transparent, configurable rule-based quality control.
3. Compare the rules against an unsupervised Isolation Forest trained only on
   earlier, pristine data.
4. Inject controlled synthetic faults with ground-truth labels for honest
   evaluation, keeping labels evaluation-only.
5. Report precision, recall, F1, specificity, FPR and confusion matrices at row,
   sensor-cell, and missingness levels.
6. Present results in a beginner-friendly React/Vite web dashboard with
   FastAPI backend.
7. Add a SNA extension: geographic k-NN graph, temperature-correlation graph,
   network centrality metrics, community detection, bipartite station-variable
   analysis, quarterly snapshots with graph edit distance, and simulated
   network resilience.
8. Implement and verify 9 read-only SNA API endpoints integrated into the
   frontend.
9. Achieve full test coverage (288 tests passing) with dataset integrity
   verified (SHA-256 unchanged).

## 3. Scope and exclusions

**In scope:**
- One cleaned CSV of 8,784 hourly observations for 2024
- Three measurement fields (temp, rhum, pres)
- Rule-based QC detection (5 rules)
- Isolation Forest anomaly detection
- Synthetic-fault evaluation with ground-truth labels
- React/Vite frontend with FastAPI backend (replacing Streamlit as primary UI)
- SNA extension: 12-station South Indian weather network
- 9 SNA API endpoints with frontend integration
- Full test suite (288 tests)
- Academic documentation (report, proposal, literature review, user manual)

**Out of scope:**
- Real labelled AWS faults (none available)
- Real-time ingestion / live AWS feed (data is historical, not live)
- Sensor calibration
- Any claim of operational accuracy
- Docker, Ubuntu, or WSL (Windows-native only)

## 4. Motivation and significance

Unlabelled real data makes supervised fault detection impossible, so the
project demonstrates a defensible screening workflow and is explicit about what
it can and cannot claim. The SNA extension adds spatial/multi-station context
that single-station analysis cannot provide.

## 5. Proposed methodology

Stage 1: Inspect data and environment
Stage 2: Validate (flag, never delete)
Stage 3: Rule-based detector
Stage 4: Synthetic fault injection with labels
Stage 5: Isolation Forest (chronological split, train-only preprocessing)
Stage 6: Evaluation (timestamp + variable alignment)
Stage 7: React/Vite dashboard with FastAPI backend
Stage 8: SNA extension (build_dataset, build_graphs, correlation_graph,
community_detection, bipartite, isomorphism, resilience, visualization)
Thresholds live in `src/config.py`. Labels never enter detector inputs.

## 6. System architecture

**Backend modules:**
- `src/config.py`: All thresholds and field metadata
- `src/data_loader.py`: Safe CSV loading
- `src/data_validation.py`: Stage 2 validation + gap detection
- `src/rule_based_detector.py`: Stage 3 rule-based detection
- `src/anomaly_injection.py`: Stage 4 synthetic faults + labels
- `src/preprocessing.py`: Stage 5 feature pipeline (train-only fit)
- `src/isolation_forest_detector.py`: Stage 5 model
- `src/evaluation.py`: Stage 6 evaluation
- `src/reporting.py`: Stage 6 CSV/JSON/PNG writers
- `src/dashboard.py`: Stage 7 read-only helpers
- `backend/main.py`: FastAPI backend (original + 9 SNA API endpoints)
- `src/sna/`: All SNA Python modules

**Frontend:**
- React/Vite single-page application
- Landing page with 6 original sections + SNA section (8 subsections)
- Vite proxy to FastAPI backend on port 8000
- Production build served by FastAPI static files

**Entry points:** `python -m src.*`, `python -m uvicorn backend.main:app`,
`npm run build` / `npm run dev`

## 7. Data sources

**Original:** `data/skyguard_cleaned_data.csv`: 8,784 rows, 4 columns
(time, temp, rhum, pres), hourly 2024-01-01 to 2024-12-31, zero nulls/
duplicates/gaps. Source documentation is not present in the repository;
`pres` units/provenance are UNCONFIRMED (see `src/config.py` `FIELD_METADATA`).
SHA-256: 8e4fbb897f5997f60387f3f6e9169927914eb3da291b6b842dffb68a4905897b

**SNA:** NOAA NCEI GHCNh hourly data for 12 South Indian stations
(https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly).
Raw files in `data/sna/raw/`, cleaned in `data/sna/cleaned/`.

## 8. Expected outcomes

Working prototype with auditable outputs: validation report, rule flags,
synthetic dataset + labels, trained model, evaluation metrics, React/Vite
dashboard, SNA graphs and metrics, 9 verified API endpoints, 288 passing
tests. Honest reporting of low Isolation Forest recall and configuration-driven
misses. All scientific limitations explicitly documented.

## 9. Tools and technologies

Python 3.13.3, pandas, numpy, scikit-learn, matplotlib, pytest, fastapi,
uvicorn, networkx 3.7. React, Vite, TypeScript. Windows 11, no Docker/WSL.

## 10. Limitations and assumptions

- `pres` meaning/units unconfirmed.
- Plausibility limits and jump thresholds are engineering screening choices,
  not WMO-verified standards.
- Synthetic faults approximate selected scenarios; magnitudes (10-25) may be
  easier than real faults.
- Real AWS ground truth is unavailable, so operational accuracy is not claimed.
- Synthetic-fault metrics are controlled-test results, not real-world accuracy.
- Rule-based detections are candidate anomalies, not confirmed sensor faults.
- Isolation Forest scores are not probabilities.
- Missing observations are not fabricated or forward-filled.
- Correlation does not establish causation.
- One correlation community is a documented network-resolution limitation.
- Resilience analysis is simulated, not real-world sensor failure experiments.
- Only 12 stations, all in South India; results do not generalise nationally.

## 11. References

Full literature review (23 verified sources, 2023-2026) is available in
`docs/sna_literature_review.md`. Key references:
- Patro & Bartakke (2025), IEEE ICORT, DOI: 10.1109/ICORT64008.2025.11115447
- Kaya et al. (2023), Sensors MDPI, DOI: 10.3390/s23052426
- Soekirno et al. (2026), JPPIPA
- Wang et al. (2025), Sensors MDPI, PMID: 39796981
- Potharaju et al. (2025), Results in Engineering, PubMed: 39981060
- Li et al. (2025), Algorithms MDPI, DOI: 10.3390/a18060359 (inferred)
- NOAA NDBC Handbook of Automated Data Quality Control (2023)
- NetworkX v3.7 documentation
- NOAA NCEI GHCNh documentation
