"""Separate SQLite storage for live METAR observations.

Design rules (live-weather spec, Phase 3):

* Completely independent of the historical 2024 dataset - this module never
  reads or writes ``data/skyguard_cleaned_data.csv`` or ``data/sna/**``.
* Primary key ``(icao, obs_time)`` -> the same METAR fetched repeatedly is
  stored exactly once (``INSERT OR IGNORE``).
* ``fetched_at`` (when WE retrieved the record) is recorded separately from
  ``obs_time`` / ``receipt_time`` (when the observation happened / was
  received by AWC).
* Every public method converts ``sqlite3``/OS errors into ``StoreError`` so
  callers (poller, API routes) can degrade gracefully instead of crashing
  FastAPI.

Database location: ``data/live/weather_observations.db`` (overridable with the
``SKYGUARD_LIVE_DB`` environment variable, used by tests).
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT

DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "live" / "weather_observations.db"

SOURCE_AWC = "AWC_METAR"

# Column order used by insert_observations (keys of each row dict).
COLUMNS: tuple[str, ...] = (
    "icao",
    "obs_time",
    "station_name",
    "temp_c",
    "dewp_c",
    "rh_pct",
    "qnh_hpa",
    "wind_dir",
    "wind_speed_kt",
    "visibility_mi",
    "raw_metar",
    "receipt_time",
    "fetched_at",
    "source",
    "qc_field",
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
    icao           TEXT NOT NULL,
    obs_time       TEXT NOT NULL,          -- AWC report time, UTC ISO-8601
    station_name   TEXT,                   -- name as reported by AWC (or registry fallback)
    temp_c         REAL,                   -- degC, NULL if missing/invalid (never 0-filled)
    dewp_c         REAL,                   -- degC, NULL if missing/invalid
    rh_pct         REAL,                   -- DERIVED (Magnus), NULL if temp/dewp missing
    qnh_hpa        REAL,                   -- QNH / altimeter setting hPa (NOT station pressure)
    wind_dir       TEXT,                   -- degrees or VRB, as reported
    wind_speed_kt  REAL,                   -- knots, as reported
    visibility_mi  REAL,                   -- statute miles, as reported
    raw_metar      TEXT NOT NULL,          -- original METAR text, preserved verbatim
    receipt_time   TEXT,                   -- AWC receipt time, UTC ISO-8601 (if given)
    fetched_at     TEXT NOT NULL,          -- when THIS backend retrieved the record
    source         TEXT NOT NULL DEFAULT 'AWC_METAR',
    qc_field       INTEGER,                -- raw AWC qcField passthrough, never interpreted
    PRIMARY KEY (icao, obs_time)           -- de-duplicates repeated fetches
);
CREATE INDEX IF NOT EXISTS idx_observations_icao_time
    ON observations (icao, obs_time DESC);
"""


class StoreError(RuntimeError):
    """Raised when the live store cannot be opened, read or written."""


def _connect(db_path: Path) -> sqlite3.Connection:
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn
    except (sqlite3.Error, OSError) as exc:
        raise StoreError(f"cannot open live store at {db_path}: {exc}") from exc


class LiveStore:
    """SQLite-backed store for live observations (one small file, no ORM)."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        resolved = db_path or os.environ.get("SKYGUARD_LIVE_DB") or DEFAULT_DB_PATH
        self.db_path = Path(resolved)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        try:
            with _connect(self.db_path) as conn:
                conn.executescript(_SCHEMA)
        except sqlite3.Error as exc:
            raise StoreError(f"cannot initialise live store schema: {exc}") from exc

    # -- write ------------------------------------------------------------
    def insert_observations(self, rows: list[dict[str, Any]]) -> int:
        """Insert parsed observations, ignoring duplicates. Returns rows added."""
        if not rows:
            return 0
        placeholders = ",".join("?" for _ in COLUMNS)
        sql = (
            f"INSERT OR IGNORE INTO observations ({','.join(COLUMNS)}) "
            f"VALUES ({placeholders})"
        )
        payload = [tuple(row.get(col) for col in COLUMNS) for row in rows]
        try:
            with _connect(self.db_path) as conn:
                cur = conn.executemany(sql, payload)
                return cur.rowcount if cur.rowcount and cur.rowcount > 0 else 0
        except sqlite3.Error as exc:
            raise StoreError(f"insert failed: {exc}") from exc

    # -- read -------------------------------------------------------------
    def latest_per_station(self) -> dict[str, dict[str, Any]]:
        """Latest observation per ICAO -> ``{icao: row_dict}``."""
        sql = (
            "SELECT o.* FROM observations o "
            "JOIN (SELECT icao, MAX(obs_time) AS max_obs "
            "      FROM observations GROUP BY icao) m "
            "ON o.icao = m.icao AND o.obs_time = m.max_obs"
        )
        try:
            with _connect(self.db_path) as conn:
                rows = conn.execute(sql).fetchall()
        except sqlite3.Error as exc:
            raise StoreError(f"latest query failed: {exc}") from exc
        return {row["icao"]: dict(row) for row in rows}

    def history(self, icao: str, limit: int = 100) -> list[dict[str, Any]]:
        """Most recent observations for one station, newest first."""
        sql = (
            "SELECT * FROM observations WHERE icao = ? "
            "ORDER BY obs_time DESC LIMIT ?"
        )
        try:
            with _connect(self.db_path) as conn:
                rows = conn.execute(sql, (icao.upper(), int(limit))).fetchall()
        except sqlite3.Error as exc:
            raise StoreError(f"history query failed: {exc}") from exc
        return [dict(row) for row in rows]

    def count_rows(self) -> int:
        try:
            with _connect(self.db_path) as conn:
                return int(conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0])
        except sqlite3.Error as exc:
            raise StoreError(f"count query failed: {exc}") from exc

    def count_stations(self) -> int:
        try:
            with _connect(self.db_path) as conn:
                return int(
                    conn.execute(
                        "SELECT COUNT(DISTINCT icao) FROM observations"
                    ).fetchone()[0]
                )
        except sqlite3.Error as exc:
            raise StoreError(f"station count query failed: {exc}") from exc


_store_instance: LiveStore | None = None


def get_store() -> LiveStore:
    """Process-wide store singleton (lazy: created on first use).

    If creation fails (e.g. unwritable directory) the exception propagates as
    ``StoreError`` on *every* call - the instance is never cached half-made,
    and the API converts the error into HTTP 503 instead of crashing.
    """
    global _store_instance
    if _store_instance is None:
        _store_instance = LiveStore()
    return _store_instance
