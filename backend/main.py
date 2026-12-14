"""SkyGuard AI - FastAPI backend for the premium React frontend.

Read-only: serves saved artifacts and computed summaries. No detector logic
is duplicated here; everything delegates to src.*.
"""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.live.poller import live_poller
from backend.live.routes import router as live_router
from src.config import PROJECT_ROOT
from src.dashboard import (
    if_threshold,
    load_confusion_matrices,
    load_evaluation_summary,
    load_if_predictions,
    load_overall_metrics,
    load_per_fault_type_metrics,
    load_review_status,
    load_rule_flags,
    load_rule_summary,
    load_sensor_data,
    load_validation_report,
    method_overlap,
    overview_counts,
    score_convention_text,
)
from src.evaluation import run_evaluation, EvaluationConfig

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Application lifecycle: manage the live-weather poller.

    ``live_poller.start()`` only creates the background task - the first AWC
    fetch happens inside it, so a slow or unavailable data source never
    blocks startup. Shutdown always cancels the task cleanly.
    """
    live_poller.start()
    try:
        yield
    finally:
        await live_poller.stop()


app = FastAPI(title="SkyGuard AI API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])

# Live-weather endpoints (additive; registered before the static mount below)
app.include_router(live_router)


@app.get("/api/overview")
def overview():
    counts = overview_counts()
    data = load_sensor_data()
    return {
        "dataset": counts.get("dataset"),
        "validation": counts.get("validation"),
        "rule": counts.get("rule"),
        "isolation_forest": counts.get("isolation_forest"),
        "overlap": method_overlap(load_rule_flags(), load_if_predictions()),
        "threshold": if_threshold(),
        "score_convention": score_convention_text(),
        "n_rows": len(data) if data is not None else 0,
    }


@app.get("/api/sensor")
def sensor(param: str = Query("temp"), start: str | None = None,
          end: str | None = None):
    data = load_sensor_data()
    if data is None:
        return {"rows": [], "flags": []}
    df = data.copy()
    if start:
        df = df[df["time"].dt.date >= pd.to_datetime(start).date()]
    if end:
        df = df[df["time"].dt.date <= pd.to_datetime(end).date()]
    rows = [{"t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
             "temp": r["temp"], "rhum": r["rhum"], "pres": r["pres"]}
            for _, r in df.iterrows()]
    flags = load_rule_flags()
    out_flags = []
    if flags is not None:
        f = flags[flags["variable"] == param]
        if start:
            f = f[f["time"].dt.date >= pd.to_datetime(start).date()]
        if end:
            f = f[f["time"].dt.date <= pd.to_datetime(end).date()]
        out_flags = [{"t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
                      "rule": r["rule"], "value": (None if pd.isna(r["value"]) else float(r["value"])),
                      "threshold": (None if pd.isna(r["threshold"]) else float(r["threshold"])),
                      "severity": r["severity"],
                      "explanation": r.get("explanation", "")}
                     for _, r in f.iterrows()]
    return {"rows": rows, "flags": out_flags, "param": param}


@app.get("/api/if-predictions")
def if_predictions(start: str | None = None, end: str | None = None,
                   flagged_only: bool = False):
    preds = load_if_predictions()
    if preds is None:
        return {"rows": []}
    df = preds.copy()
    if start:
        df = df[df["time"].dt.date >= pd.to_datetime(start).date()]
    if end:
        df = df[df["time"].dt.date <= pd.to_datetime(end).date()]
    if flagged_only:
        df = df[df["is_anomaly"].astype(bool)]
    rows = [{"t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
             "raw_score": float(r["raw_score"]),
             "anomaly_score": float(r["anomaly_score"]),
             "prediction": int(r["prediction"]),
             "is_anomaly": bool(r["is_anomaly"])} for _, r in df.iterrows()]
    return {"rows": rows, "threshold": if_threshold()}


@app.get("/api/rule-flags")
def rule_flags(sensor: str | None = None):
    f = load_rule_flags()
    if f is None:
        return {"rows": []}
    if sensor:
        f = f[f["variable"] == sensor]
    rows = [{"t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
             "variable": r["variable"], "rule": r["rule"],
             "value": (None if pd.isna(r["value"]) else float(r["value"])),
             "threshold": (None if pd.isna(r["threshold"]) else float(r["threshold"])),
             "severity": r["severity"],
             "explanation": r.get("explanation", "")} for _, r in f.iterrows()]
    return {"rows": rows}


@app.get("/api/investigation")
def investigation(detector: str = "rule_based", sensor: str | None = None):
    """Return detection records. ``detector`` and ``sensor`` accept either a
    single value (legacy) or a comma-separated list, e.g.
    ``detector=rule_based,isolation_forest&sensor=temp,rhum,pres``."""
    from src.dashboard import build_if_investigation, build_rule_investigation

    known_detectors = {"rule_based", "isolation_forest"}
    known_sensors = {"temp", "rhum", "pres"}

    detectors = {d.strip() for d in detector.split(",") if d.strip()}
    if not detectors or not detectors <= known_detectors:
        raise HTTPException(
            status_code=400,
            detail=f"detector must be a comma-separated subset of {sorted(known_detectors)}",
        )

    sensors: set[str] | None = None
    if sensor is not None and sensor.strip():
        sensors = {s.strip() for s in sensor.split(",") if s.strip()}
        if not sensors <= known_sensors:
            raise HTTPException(
                status_code=400,
                detail=f"sensor must be a comma-separated subset of {sorted(known_sensors)}",
            )

    frames = []
    if "rule_based" in detectors:
        flags = load_rule_flags()
        if flags is not None and sensors:
            flags = flags[flags["variable"].isin(sensors)]
        frames.append(build_rule_investigation(flags, load_sensor_data()))
    if "isolation_forest" in detectors:
        # Isolation Forest flags are row-level (all three sensors jointly),
        # so they are not filtered by the per-sensor filter.
        frames.append(build_if_investigation(load_if_predictions()))

    frames = [f for f in frames if f is not None and not f.empty]
    if not frames:
        return {"rows": [], "threshold": if_threshold()}
    inv = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]
    rows = []
    for _, r in inv.iterrows():
        rows.append({
            "t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
            "detector": r["detector"],
            "variable": r.get("variable"),
            "rule": r.get("rule"),
            "anomaly_score": (None if pd.isna(r.get("anomaly_score")) else
                              float(r["anomaly_score"])),
            "reason": r.get("reason"),
            "review_status": r.get("review_status"),
            "temp": (None if pd.isna(r.get("temp")) else float(r["temp"])),
            "rhum": (None if pd.isna(r.get("rhum")) else float(r["rhum"])),
            "pres": (None if pd.isna(r.get("pres")) else float(r["pres"])),
        })
    return {"rows": rows, "threshold": if_threshold()}


@app.get("/api/neighborhood")
def neighborhood_ep(t: str, n: int = 6):
    from src.dashboard import neighborhood
    data = load_sensor_data()
    if data is None:
        return {"rows": []}
    nb = neighborhood(data, pd.to_datetime(t), n=n)
    rows = [{"t": r["time"].strftime("%Y-%m-%dT%H:%M:%S"),
             "temp": r["temp"], "rhum": r["rhum"], "pres": r["pres"]}
            for _, r in nb.iterrows()]
    return {"rows": rows, "target": t}


@app.get("/api/evaluation/summary")
def eval_summary():
    return load_evaluation_summary() or {}


@app.get("/api/evaluation/metrics")
def eval_metrics():
    df = load_overall_metrics()
    return {"rows": df.to_dict(orient="records") if df is not None else []}


@app.get("/api/evaluation/confusion")
def eval_confusion():
    return load_confusion_matrices() or {}


@app.get("/api/evaluation/per-fault")
def eval_per_fault():
    df = load_per_fault_type_metrics()
    return {"rows": df.to_dict(orient="records") if df is not None else []}


@app.get("/api/validation")
def validation():
    return load_validation_report() or {}


@app.get("/api/rule-summary")
def rule_summary():
    return load_rule_summary() or {}


@app.get("/api/review-status")
def review_status():
    from src.dashboard import load_review_status
    df = load_review_status()
    return {"rows": df.to_dict(orient="records") if not df.empty else []}


@app.post("/api/review-status")
def post_review_status(payload: dict):
    from src.dashboard import save_review_status
    df = load_review_status()
    new = pd.DataFrame([{
        "time": payload["time"], "detector": payload["detector"],
        "sensor": payload.get("sensor", "all"), "status": payload["status"],
        "note": payload.get("note", ""),
        "updated_at": pd.Timestamp.now(),
    }])
    df = pd.concat([df, new], ignore_index=True)
    save_review_status(df)
    return {"ok": True}


@app.get("/api/method-overlap")
def method_overlap_ep():
    return method_overlap(load_rule_flags(), load_if_predictions())


@app.get("/api/score-convention")
def score_conv():
    return {"text": score_convention_text(), "threshold": if_threshold()}


# ---------------------------------------------------------------------------
# SNA extension endpoints (read-only, served from outputs/sna/)
# ---------------------------------------------------------------------------

_SNA_ROOT = PROJECT_ROOT / "outputs" / "sna"


def _read_csv(rel_path: str):
    """Read a CSV from outputs/sna/, returning an empty dict on missing file.
    NaN values are converted to None for JSON serialization compatibility."""
    p = _SNA_ROOT / rel_path
    if not p.exists():
        return {}
    df = pd.read_csv(p)
    # Replace NaN with None so JSON serialization works (NaN is not valid JSON).
    # astype(object) is required first because float columns cannot natively hold None;
    # without it, df.where(..., None) leaves NaN in float columns.
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    return df.to_dict(orient="records")


@app.get("/api/sna/overview")
def sna_overview():
    """High-level network overview (nodes, edges, density for both graphs)."""
    net = _read_csv("metrics/network_summary.csv")
    return {"networks": net}


@app.get("/api/sna/metrics")
def sna_metrics():
    """Node-level SNA metrics for both geographic and correlation graphs."""
    return {"nodes": _read_csv("metrics/combined_node_metrics.csv")}


@app.get("/api/sna/geographic")
def sna_geographic():
    """Geographic k-NN graph: nodes with coordinates + edges with distances."""
    nodes = _read_csv("geographic/geographic_nodes.csv")
    edges = _read_csv("geographic/geographic_edges.csv")
    return {"nodes": nodes, "edges": edges}


@app.get("/api/sna/correlation")
def sna_correlation():
    """Temperature-anomaly correlation graph edges."""
    edges = _read_csv("correlation/correlation_edges.csv")
    return {"edges": edges}


@app.get("/api/sna/bipartite")
def sna_bipartite():
    """Station-variable bipartite graph edges with observation counts."""
    edges = _read_csv("bipartite/bipartite_edges.csv")
    return {"edges": edges}


@app.get("/api/sna/bipartite/weighted")
def sna_bipartite_weighted():
    """Weighted per-station and per-variable summaries."""
    return {
        "stations": _read_csv("bipartite/weighted_station_summary.csv"),
        "variables": _read_csv("bipartite/weighted_variable_summary.csv"),
    }


@app.get("/api/sna/communities")
def sna_communities():
    """Community assignments from greedy modularity maximisation."""
    return {"communities": _read_csv("communities/community_assignments.csv")}


@app.get("/api/sna/isomorphism")
def sna_isomorphism():
    """Quarterly snapshot comparison with identity-preserving graph edit distance."""
    return {"snapshots": _read_csv("isomorphism/snapshot_comparison.csv")}


@app.get("/api/sna/resilience")
def sna_resilience():
    """Resilience results for random and targeted node removal."""
    return {
        "geographic": {
            "random": _read_csv("resilience/geographic/resilience_random.csv"),
            "targeted_degree": _read_csv("resilience/geographic/resilience_targeted_degree.csv"),
            "targeted_betweenness": _read_csv("resilience/geographic/resilience_targeted_betweenness.csv"),
        },
        "correlation": {
            "random": _read_csv("resilience/correlation/resilience_random.csv"),
            "targeted_degree": _read_csv("resilience/correlation/resilience_targeted_degree.csv"),
            "targeted_betweenness": _read_csv("resilience/correlation/resilience_targeted_betweenness.csv"),
        },
    }


# Serve the built React frontend (if present) at the root.
_DIST = PROJECT_ROOT / "frontend" / "dist"
if _DIST.exists():
    app.mount("/", StaticFiles(directory=str(_DIST), html=True), name="frontend")