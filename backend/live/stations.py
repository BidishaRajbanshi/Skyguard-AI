"""Verified live-station registry for the SkyGuard AI live-weather feature.

All 12 ICAO identifiers were verified against the Aviation Weather Center
``stationinfo`` endpoint during the feasibility audit (2026-11-24): every
identifier exists in AWC's database and is designated as a METAR station.
Station names match ``data/sna/metadata/station_metadata.csv`` (the historical
SNA dataset), so the live feature observes the *same* 12 stations.

This registry is the single source of truth for the ingestion module and the
``/api/live/*`` endpoints. It is intentionally independent of the historical
data files: nothing here reads or writes the 2024 dataset.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LiveStation:
    """One station that the live ingestion polls for METAR observations."""

    icao: str
    station_name: str
    station_id: str  # historical dataset identifier (INI0000 + ICAO)


# Order follows the approved station table from the implementation spec.
STATIONS: tuple[LiveStation, ...] = (
    LiveStation("VOBL", "Bangalore Intl Airport", "INI0000VOBL"),
    LiveStation("VOMM", "Chennai Intl", "INI0000VOMM"),
    LiveStation("VOHS", "Hyderabad Intl Airport", "INI0000VOHS"),
    LiveStation("VOCI", "Cochin Intl", "INI0000VOCI"),
    LiveStation("VOTV", "Thiruvananthapuram Intl", "INI0000VOTV"),
    LiveStation("VOCL", "Calicut", "INI0000VOCL"),
    LiveStation("VOTP", "Tirupati", "INI0000VOTP"),
    LiveStation("VOAR", "Arkonam", "INI0000VOAR"),
    LiveStation("VOGO", "Goa Intl", "INI0000VOGO"),
    LiveStation("VOTK", "Tuticorin", "INI0000VOTK"),
    LiveStation("VOMY", "Mysore", "INI0000VOMY"),
    LiveStation("VOSM", "Salem", "INI0000VOSM"),
)

ICAO_LIST: tuple[str, ...] = tuple(s.icao for s in STATIONS)
ICAO_SET: frozenset[str] = frozenset(ICAO_LIST)
NAME_BY_ICAO: dict[str, str] = {s.icao: s.station_name for s in STATIONS}
STATION_ID_BY_ICAO: dict[str, str] = {s.icao: s.station_id for s in STATIONS}
