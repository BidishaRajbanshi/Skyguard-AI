"""Additive read-only API for the live-weather feature.

Endpoints (Phase 4 of the live-weather spec):

* ``GET /api/live/latest``  - latest known observation for each of the 12
  stations (stations with no stored observation are still listed, with NULL
  measurements and ``freshness: "no_observation"`` - never invented values).
* ``GET /api/live/history`` - recent stored observations for one station.
* ``GET /api/live/status``  - ingestion service health + per-station freshness.

None of these change any existing API contract, and none of them read the
historical 2024 dataset.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from .freshness import FRESHNESS_STATUSES, classify_iso
from .poller import live_poller
from .stations import ICAO_SET, NAME_BY_ICAO, STATIONS, STATION_ID_BY_ICAO
from .store import SOURCE_AWC, StoreError, get_store

router = APIRouter()


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _store():
    """Indirection so tests can monkeypatch the store used by the routes."""
    return get_store()


@router.get("/api/live/latest")
def live_latest() -> dict[str, Any]:
    """Latest observation per station + freshness classification (UTC)."""
    now = _now()
    try:
        rows = _store().latest_per_station()
    except StoreError as exc:
        raise HTTPException(status_code=503, detail=f"live store unavailable: {exc}")

    stations: list[dict[str, Any]] = []
    for st in STATIONS:
        row = rows.get(st.icao)
        status, age = classify_iso(st.icao, row["obs_time"] if row else None, now)
        entry: dict[str, Any] = {
            "icao": st.icao,
            "station_name": st.station_name,
            "station_id": st.station_id,
            "temp_c": None,
            "dewp_c": None,
            "rh_pct": None,
            "rh_derived": False,
            "qnh_hpa": None,
            "pressure_type": "QNH",
            "wind_dir": None,
            "wind_speed_kt": None,
            "visibility_mi": None,
            "obs_time": None,
            "receipt_time": None,
            "fetched_at": None,
            "age_seconds": None,
            "age_minutes": None,
            "freshness": status,
            "raw_metar": None,
            "source": SOURCE_AWC,
        }
        if row is not None:
            entry.update(
                {
                    "temp_c": row["temp_c"],
                    "dewp_c": row["dewp_c"],
                    "rh_pct": row["rh_pct"],
                    "rh_derived": row["rh_pct"] is not None,
                    "qnh_hpa": row["qnh_hpa"],
                    "wind_dir": row["wind_dir"],
                    "wind_speed_kt": row["wind_speed_kt"],
                    "visibility_mi": row["visibility_mi"],
                    "obs_time": row["obs_time"],
                    "receipt_time": row["receipt_time"],
                    "fetched_at": row["fetched_at"],
                    "age_seconds": (age * 60.0) if age is not None else None,
                    "age_minutes": age,
                    "freshness": status,
                    "raw_metar": row["raw_metar"],
                }
            )
        stations.append(entry)

    return {
        "source": SOURCE_AWC,
        "generated_at": _iso(now),
        "station_count": len(stations),
        "reporting_count": sum(
            1 for s in stations if s["freshness"] in ("fresh", "delayed")
        ),
        "stations": stations,
    }


@router.get("/api/live/history")
def live_history(
    icao: str = Query(..., description="ICAO identifier, e.g. VOBL"),
    limit: int = Query(100, ge=1, le=500, description="Max rows (1-500), newest first"),
) -> dict[str, Any]:
    """Stored observations for one station, newest first."""
    icao_u = icao.strip().upper()
    if icao_u not in ICAO_SET:
        raise HTTPException(
            status_code=400,
            detail=f"unknown ICAO '{icao}'; expected one of {sorted(ICAO_SET)}",
        )
    try:
        rows = _store().history(icao_u, limit)
    except StoreError as exc:
        raise HTTPException(status_code=503, detail=f"live store unavailable: {exc}")
    return {
        "icao": icao_u,
        "station_name": NAME_BY_ICAO[icao_u],
        "count": len(rows),
        "limit": limit,
        "source": SOURCE_AWC,
        "rows": rows,
    }


@router.get("/api/live/status")
def live_status() -> dict[str, Any]:
    """Ingestion service health, reachability and per-station freshness (UTC)."""
    now = _now()
    try:
        store = _store()
        total = store.count_rows()
        stations_with = store.count_stations()
        latest = store.latest_per_station()
    except StoreError as exc:
        raise HTTPException(status_code=503, detail=f"live store unavailable: {exc}")

    per_station: list[dict[str, Any]] = []
    for st in STATIONS:
        row = latest.get(st.icao)
        status, age = classify_iso(st.icao, row["obs_time"] if row else None, now)
        per_station.append(
            {
                "icao": st.icao,
                "station_name": st.station_name,
                "station_id": STATION_ID_BY_ICAO[st.icao],
                "has_observation": row is not None,
                "obs_time": row["obs_time"] if row else None,
                "age_minutes": age,
                "freshness": status,
            }
        )

    return {
        **live_poller.status(now),
        "stations_with_observations": stations_with,
        "total_observations": total,
        "freshness_statuses": list(FRESHNESS_STATUSES),
        "per_station": per_station,
    }
