"""Aviation Weather Center (AWC) METAR client - the live data source.

Endpoint (verified live during the 2026-11-24 feasibility audit):

    https://aviationweather.gov/api/site/metar?ids=VOBL,...&format=json&hours=2

Access rules taken from https://aviationweather.gov/data/api/ that this
client respects:

* No API key required.
* A descriptive custom ``User-Agent`` must be set (avoids automated filtering).
* Rate limit: 100 requests/minute - we make ONE batched request for all 12
  stations per poll (default every 10 minutes), far below the limit.
* HTTP 204 = valid request, no data (not an error).
* HTTP 429 = rate limited -> caller should back off.
* HTTP 5xx = server trouble -> caller should retry later.
* CORS is not offered by AWC, so all requests originate server-side; React
  never calls AWC directly.

Nothing in this module fabricates data: unparsable records are dropped, and
invalid field values are stored as NULL (see ``.measurements``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import httpx

from .measurements import (
    DEWP_LIMITS,
    QNH_LIMITS,
    TEMP_LIMITS,
    VISIBILITY_LIMITS,
    WIND_SPEED_LIMITS,
    clean_value,
    derive_rh_pct,
)
from .stations import ICAO_LIST, NAME_BY_ICAO

AWC_METAR_URL = "https://aviationweather.gov/api/site/metar"
USER_AGENT = (
    "SkyGuard-AI-LiveWeather/1.0 "
    "(academic research project; METAR ingestion; Python httpx)"
)
DEFAULT_TIMEOUT_SECONDS = 30.0
DEFAULT_HOURS = 2  # how far back to look - catches up after short outages


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(value: Any) -> str | None:
    """Normalize an ISO-8601 timestamp to canonical ``YYYY-MM-DDTHH:MM:SSZ``."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_epoch(value: Any) -> str | None:
    """Convert an AWC ``obsTime`` unix epoch (seconds) to canonical UTC ISO."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
    except (OverflowError, OSError, ValueError):
        return None


def parse_metar_record(rec: Any, fetched_at: str) -> dict[str, Any] | None:
    """Convert one AWC JSON record into a storage row.

    Returns ``None`` when the record cannot be trusted at all (not a dict,
    missing ICAO, missing raw METAR text, or missing observation timestamp -
    without an observation timestamp the record cannot be de-duplicated).
    Individual invalid measurements become ``None``; they are never zero-filled.
    """
    if not isinstance(rec, dict):
        return None
    icao = rec.get("icaoId")
    if not isinstance(icao, str) or not icao.strip():
        return None
    icao = icao.strip().upper()

    raw = rec.get("rawOb")
    if not isinstance(raw, str) or not raw.strip():
        return None  # the original METAR must be preserved; reject if absent

    obs_time = _parse_iso(rec.get("reportTime")) or _parse_epoch(rec.get("obsTime"))
    if obs_time is None:
        return None

    temp = clean_value(rec.get("temp"), TEMP_LIMITS)
    dewp = clean_value(rec.get("dewp"), DEWP_LIMITS)
    qnh = clean_value(rec.get("altim"), QNH_LIMITS)  # METAR Q-group = QNH, hPa

    wdir = rec.get("wdir")
    wind_dir = str(wdir) if isinstance(wdir, (str, int, float)) and not isinstance(wdir, bool) else None

    name = rec.get("name")
    station_name = (
        name.strip()
        if isinstance(name, str) and name.strip()
        else NAME_BY_ICAO.get(icao)
    )

    qc = rec.get("qcField")
    qc_field = int(qc) if isinstance(qc, (int, float)) and not isinstance(qc, bool) else None

    return {
        "icao": icao,
        "obs_time": obs_time,
        "station_name": station_name,
        "temp_c": temp,
        "dewp_c": dewp,
        # DERIVED from temp/dewp (Magnus) - AWC records carry no measured RH:
        "rh_pct": derive_rh_pct(temp, dewp),
        "qnh_hpa": qnh,  # QNH (altimeter setting), NOT raw station pressure
        "wind_dir": wind_dir,
        "wind_speed_kt": clean_value(rec.get("wspd"), WIND_SPEED_LIMITS),
        "visibility_mi": clean_value(rec.get("visib"), VISIBILITY_LIMITS),
        "raw_metar": raw.strip(),
        "receipt_time": _parse_iso(rec.get("receiptTime")),
        "fetched_at": fetched_at,
        "source": "AWC_METAR",
        # stored raw, never interpreted: qcField semantics are NOT verified
        # in the AWC documentation reviewed during the feasibility audit.
        "qc_field": qc_field,
    }


@dataclass
class FetchResult:
    """Outcome of one batched AWC request (never raises to the caller)."""

    ok: bool
    observations: list[dict[str, Any]] = field(default_factory=list)
    error: str | None = None
    http_status: int | None = None
    rate_limited: bool = False
    no_data: bool = False  # HTTP 204: valid request, nothing to report
    fetched_at: str = ""


class AwcClient:
    """Small synchronous httpx client for the batched METAR query.

    A ``transport`` can be injected (``httpx.MockTransport``) so tests run
    entirely offline - the test suite never depends on AWC availability.
    """

    def __init__(
        self,
        transport: httpx.BaseTransport | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        hours: int = DEFAULT_HOURS,
    ) -> None:
        self._hours = hours
        self._client = httpx.Client(
            transport=transport,
            timeout=httpx.Timeout(timeout),
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            follow_redirects=True,
        )

    @property
    def hours(self) -> int:
        return self._hours

    def close(self) -> None:
        self._client.close()

    def fetch_latest(self) -> FetchResult:
        """Fetch all 12 stations in ONE request. Never raises."""
        fetched_at = _now_iso()
        params = {
            "ids": ",".join(ICAO_LIST),
            "format": "json",
            "hours": str(self._hours),
        }
        try:
            resp = self._client.get(AWC_METAR_URL, params=params)
        except httpx.HTTPError as exc:
            return FetchResult(
                ok=False,
                error=f"network error: {type(exc).__name__}: {exc}",
                fetched_at=fetched_at,
            )
        except Exception as exc:  # defensive: the poller must never die
            return FetchResult(
                ok=False,
                error=f"unexpected fetch error: {type(exc).__name__}: {exc}",
                fetched_at=fetched_at,
            )

        status = resp.status_code
        if status == 204:  # valid request, no data available
            return FetchResult(ok=True, no_data=True, http_status=204, fetched_at=fetched_at)
        if status == 429:
            return FetchResult(
                ok=False,
                rate_limited=True,
                http_status=429,
                error="rate limited by AWC (HTTP 429)",
                fetched_at=fetched_at,
            )
        if status >= 500:
            return FetchResult(
                ok=False,
                http_status=status,
                error=f"AWC server error (HTTP {status})",
                fetched_at=fetched_at,
            )
        if status != 200:
            return FetchResult(
                ok=False,
                http_status=status,
                error=f"unexpected HTTP status {status}",
                fetched_at=fetched_at,
            )

        try:
            payload = resp.json()
        except ValueError:
            return FetchResult(
                ok=False,
                http_status=200,
                error="AWC response was not valid JSON",
                fetched_at=fetched_at,
            )
        if not isinstance(payload, list):
            return FetchResult(
                ok=False,
                http_status=200,
                error="unexpected AWC payload shape (expected a JSON list)",
                fetched_at=fetched_at,
            )

        observations: list[dict[str, Any]] = []
        for item in payload:
            parsed = parse_metar_record(item, fetched_at)
            if parsed is not None:
                observations.append(parsed)
        return FetchResult(
            ok=True,
            observations=observations,
            http_status=200,
            fetched_at=fetched_at,
        )
