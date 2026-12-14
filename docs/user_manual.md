# SkyGuard AI — User Manual and Demonstration Guide

**Project:** SkyGuard AI — Intelligent Anomaly Detection for AWS Sensor Data  
**Version:** 1.0  
**Environment:** Windows 11, Python 3.13.3, No Docker/WSL  
**Website:** http://localhost:8000 (backend) or http://localhost:5173 (Vite dev)

---

## 1. How to Start the Application

### Prerequisites
- Python 3.13.3 installed
- Node.js installed (for frontend development)
- Project located at `C:\Users\vidis\Desktop\SkyGuard-AI`

### Step 1: Create and activate Python virtual environment

```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Step 2: Install frontend dependencies (first time only)

```powershell
cd frontend
npm install
cd ..
```

### Step 3: Build the frontend

```powershell
cd frontend
npm run build
cd ..
```

### Step 4: Start the backend server

```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Step 5: Open the website

Open your browser and navigate to:

**http://localhost:8000**

The FastAPI backend serves the built React frontend. All API endpoints are
available under `/api/*`.

### Alternative: Live frontend development (hot reload)

Terminal 1:
```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Terminal 2:
```powershell
cd C:\Users\vidis\Desktop\SkyGuard-AI\frontend
npm run dev
```

Then open **http://localhost:5173** (Vite proxies `/api` to the backend).

---

## 2. What the Overview Displays

The Overview section shows:

- **Dataset info**: Number of rows, validation status, rule-based flags, Isolation Forest predictions
- **Method overlap**: How many anomalies are detected by both rule-based and Isolation Forest
- **Threshold**: The Isolation Forest anomaly score threshold
- **Score convention**: Explanation that higher anomaly_score = more anomalous (not a probability)

Key facts:
- 8,784 hourly observations from 2024
- Columns: time, temp, rhum, pres
- No rows deleted during validation
- Pressure (pres) units/provenance are UNCONFIRMED

---

## 3. How to Explore Sensor Data

Navigate to the **Explore** section from the top navigation menu.

Features:
- View time-series data for temperature, relative humidity, and pressure
- Filter by date range (start and end)
- See rule-based flags overlaid on the data
- Investigate individual anomalies with context (neighboring readings)

---

## 4. How to Investigate an Anomaly

Navigate to the **Anomalies** section.

Features:
- View detection records from rule-based and/or Isolation Forest detectors
- Filter by detector type (rule_based, isolation_forest, or both)
- Filter by sensor variable (temp, rhum, pres, or all)
- See anomaly scores, reasons, and review status
- Update review status (flag as confirmed, false positive, etc.)

---

## 5. How to Interpret the Detector Results

### Rule-Based Detector

| Metric | Value |
|--------|-------|
| Precision | 0.197 |
| Recall | 0.245 |
| F1 | 0.218 |

**Interpretation:**
- ~20% of rule flags are true anomalies (precision)
- ~25% of actual anomalies are caught (recall)
- Flags are **screening candidates**, not confirmed faults
- Low precision is expected: natural weather variation triggers many flags
- Catches: spikes, missing blocks, communication gaps
- Misses: gradual drift, flatlines under 12 hours, low-amplitude noise

### Isolation Forest

| Metric | Value |
|--------|-------|
| Precision | 0.200 |
| Recall | 0.011 |
| F1 | 0.020 |

**Interpretation:**
- Very low recall: Isolation Forest misses most synthetic faults
- Scores are **not probabilities** — they are anomaly scores
- Trained only on pristine Jan-Jun 2024 data
- Does not detect communication gaps (by design — no gap concept)
- Result is an honest controlled-test result, not a bug

---

## 6. How to Understand the Evaluation

Evaluation levels:

| Level | Universe | What counts as positive |
|-------|----------|------------------------|
| Row | Timestamps in test slice | Timestamp with ≥ 1 fault label |
| Cell | timestamp × {temp, rhum, pres} | Labelled cell still present |
| Missing | All expected hourly slots | Removed timestamp |

**Key rules:**
- Labels are evaluation-only, never fed to detectors
- Comparison by TIME + VARIABLE, never by row number
- 0/0 denominator yields 0.0
- Small per-type samples are not conclusive
- Synthetic-fault results do not prove real-world accuracy

---

## 7. How to Inspect Data Quality

Navigate to the **Data Quality** section (mobile menu only) or check the Overview.

Data quality facts:
- 0 missing values, 0 duplicates, 0 timestamp issues, 0 gaps in original data
- Plausibility limits: temp (-40 to 55°C), rhum (0-100%), pres (870-1085 hPa)
- Jump thresholds: temp 5°C/h, rhum 20%/h, pres 5 hPa/h
- Flatline threshold: ≥ 12 consecutive hours of identical values

---

## 8. How to Navigate to SNA

The **SNA** section is accessible from the top navigation menu (label: "SNA", full: "Station network analysis").

SNA is a separate 12-station South Indian weather network analysis. It does not use the original single-station AWS data.

---

## 9. How to Interpret Each SNA Section

### §1 Network Overview

- **12 stations** in South India (verified against NOAA GHCNh)
- **32 geographic edges** (k-NN, k=4, great-circle distance)
- **63 correlation edges** (|r| > 0.5, min 720 overlapping hours)
- Geographic density: 0.485; Correlation density: 0.955
- Geographic = physical proximity model, not weather claim
- Correlation = weather-pattern similarity, not causation

### §2 Geographic Network

- Stations connect to their 4 nearest geographic neighbours
- Edge weight = 1 / distance (closer = stronger)
- Undirected, no self-loops
- Station table shows coordinates, elevation, observation counts

### §3 Correlation Network

- Temperature anomaly = temperature minus monthly climatology
- Edge exists when |Pearson r| > 0.5 AND overlap ≥ 720 hours
- Positive = anomalies move together; negative = move oppositely
- No forward filling of missing observations

### §4 Network Analysis Metrics

| Metric | Meaning |
|--------|---------|
| Degree centrality | How many neighbours a station connects to |
| Betweenness | How often a station lies on shortest paths |
| Closeness | Average inverse path distance to all stations |
| Clustering | How interconnected a station's neighbours are |
| PageRank | Stations referenced by well-connected neighbours |

**Caveat:** Centrality = network position, not meteorological importance.

### §5 Community Detection

- Algorithm: Greedy modularity maximisation (Louvain-like), resolution 1.0
- Result: **One community** containing all 12 stations
- At |r| > 0.5, the network is too dense to split into sub-communities
- Not proof that all stations behave identically — a resolution limitation

### §6 Bipartite Analysis

- Node set 1: 12 stations; Node set 2: 3 variables (temp, rhum, pressure)
- Edge: Station-variable pair with ≥ 1 valid observation
- Pressure: GHCNh altimeter column (sea-level-reduced hPa), not raw pressure
- Humidity: Marked as derived (Code D) where calculated from temp + dew point
- Unweighted station projection = complete graph (all stations share all 3 variables)
- Weighted view reveals data availability differences, not station reliability

### §7 Temporal Network Snapshots

- Quarterly correlation graphs (Q1-Q4 2024)
- Same preprocessing for all quarters
- Edge counts: Q1=65, Q2=59, Q3=47, Q4=49
- Jaccard similarity vs Q1: 0.655-0.908
- Graph edit distance (station identity preserved): see table

### §8 Network Resilience

- Simulated station-node removal (NOT real-world failure)
- Random removal: 5 seeded trials averaged per step
- Targeted removal: highest-degree/betweenness station removed first
- Measured: components, largest component size, fraction of original/remaining
- Geographic graph fragments faster under random removal (small dense network)

---

## 10. Important Scientific Qualifications

1. Original data is **historical**, not a live AWS feed
2. Synthetic faults are **controlled evaluation**, not real sensor failures
3. Synthetic results do **not** prove real-world accuracy
4. Rule-based flags are **candidates**, not confirmed faults
5. Isolation Forest scores are **not probabilities**
6. Pressure units/provenance are **unconfirmed**
7. SNA pressure uses **altimeter** field (sea-level-reduced hPa)
8. Missing observations are **not fabricated or forward-filled**
9. Correlation does **not** establish causation
10. Resilience experiments are **simulations**, not real-world evidence

---

## Demonstration Script

### What to Show
1. **Overview**: 8,784 rows, dataset stats, method overlap
2. **Explore**: Time-series data with date filtering
3. **Anomalies**: Rule-based vs Isolation Forest comparison
4. **SNA**: All 8 sections — especially Network Overview (12 stations, 32+63 edges) and Resilience
5. **API**: Show http://localhost:8000/api/sna/overview returns JSON

### What to Say
- "This screens AWS sensor data for anomalies using rule-based QC and Isolation Forest"
- "Results are from controlled synthetic-fault evaluation, not real-world deployment"
- "The SNA extension analyses a separate 12-station South Indian network"
- "Pressure units are unconfirmed; correlation does not imply causation"
- "All 288 tests pass; dataset SHA-256 is verified unchanged"

### What Result to Highlight
- Rule-based detector catches all 3 communication gaps (precision 1.0, recall 1.0)
- SNA shows strong cross-station correlation (63 of 66 possible edges at |r| > 0.5)
- Full test suite passes (288/288)
- Original dataset unchanged (SHA-256 verified)
