"""Station-aware freshness classification for live observations.

Reporting cadence is NOT uniform across the 12 stations, so freshness must be
station-aware. The thresholds and reporting windows below are engineering
choices derived from the feasibility audit of 2026-11-24 (a measured 24-hour
AWC sampling window) and the coverage windows recorded for the same stations
in ``data/sna/metadata/station_metadata.csv``:

* Chennai, Hyderabad, Cochin, Thiruvananthapuram, Calicut reported every
  30 minutes without gap; Bangalore and Tirupati ~30 min with occasional
  misses -> ``fresh`` allowance of 75 min tolerates one missed slot.
* Mysore and Salem report only during the daytime (live audit: 03:30-13:00
  UTC and 03:00-12:00 UTC; the 2024 metadata agrees) -> at night they are in
  an EXPECTED reporting gap, which is NOT a failure.
* Arkonam is irregular (audit: gaps up to ~3.5 h inside its day window);
  Goa and Tuticorin are ~hourly -> longer ``delayed`` allowance.

Statuses: ``fresh`` | ``delayed`` | ``stale`` | ``no_observation`` |
``expected_gap``. No value is ever forward-filled or interpolated, and no
station is labelled failed merely because it is inside its expected quiet
period.
"""

from __future__ import annotations

from datetime import datetime, timezone

FRESH_WITHIN_MIN = 75.0       # 2.5 x 30-min cadence: allows one missed slot
DELAYED_WITHIN_MIN = 240.0    # default "late but plausible" ceiling (4 h)

# Stations with slower / irregular cadence get a longer delayed ceiling.
STATION_DELAYED_WITHIN_MIN: dict[str, float] = {
    "VOAR": 360.0,  # irregular reporter (audit: gaps up to ~3.5 h)
    "VOGO": 360.0,  # mixed 30/60-min cadence
    "VOTK": 360.0,  # ~hourly
    "VOMY": 360.0,  # daytime-only, ~hourly
    "VOSM": 360.0,  # daytime-only, ~hourly
}

# Expected reporting windows (UTC hours; start inclusive, end exclusive).
# Only stations whose daytime-only pattern is corroborated by BOTH the live
# audit and the 2024 metadata are listed; everyone else reports ~24 h.
EXPECTED_REPORTING_WINDOW_UTC: dict[str, tuple[float, float]] = {
    "VOMY": (3.0, 14.5),  # audit 03:30-13:00 UTC; 2024 metadata 03:00-14:30
    "VOSM": (3.0, 12.0),  # audit 03:00-12:00 UTC; 2024 metadata 03:00-12:00
}

FRESHNESS_STATUSES: tuple[str, ...] = (
    "fresh",
    "delayed",
    "stale",
    "no_observation",
    "expected_gap",
)


def parse_iso_utc(value: str | None) -> datetime | None:
    """Parse a stored ``YYYY-MM-DDTHH:MM:SSZ`` timestamp to an aware UTC datetime."""
    if not isinstance(value, str) or not value:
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
    return dt.astimezone(timezone.utc)


def age_minutes(obs_time: datetime | None, now: datetime) -> float | None:
    """Minutes since the observation, never negative (clock skew -> 0)."""
    if obs_time is None:
        return None
    delta = (now - obs_time).total_seconds() / 60.0
    return max(0.0, delta)


def in_expected_window(icao: str, now: datetime) -> bool | None:
    """True/False when the station has a known window, else None (unknown)."""
    window = EXPECTED_REPORTING_WINDOW_UTC.get(icao.upper())
    if window is None:
        return None
    hour = now.hour + now.minute / 60.0 + now.second / 3600.0
    start, end = window
    return start <= hour < end


def classify(
    icao: str,
    obs_time: datetime | None,
    now: datetime,
) -> tuple[str, float | None]:
    """Classify one station's latest observation.

    Returns ``(status, age_minutes)``. Decision order:

    1. no observation ever stored        -> ``no_observation``
    2. age <= fresh threshold            -> ``fresh`` (always wins, even
                                             during a quiet period)
    3. outside a known reporting window  -> ``expected_gap`` (the station is
                                             in its expected quiet period -
                                             silence there is NOT a failure)
    4. age <= delayed threshold          -> ``delayed``
    5. otherwise                         -> ``stale``
    """
    icao_u = icao.upper()
    age = age_minutes(obs_time, now)
    if obs_time is None or age is None:
        return "no_observation", None
    if age <= FRESH_WITHIN_MIN:
        return "fresh", age
    if in_expected_window(icao_u, now) is False:
        return "expected_gap", age
    delayed_within = STATION_DELAYED_WITHIN_MIN.get(icao_u, DELAYED_WITHIN_MIN)
    if age <= delayed_within:
        return "delayed", age
    return "stale", age


def classify_iso(
    icao: str,
    obs_time_iso: str | None,
    now: datetime,
) -> tuple[str, float | None]:
    """``classify`` for stored ISO strings; unparsable timestamps count as missing."""
    return classify(icao, parse_iso_utc(obs_time_iso), now)
