"""Live-weather ingestion package (Aviation Weather Center METAR source).

This package is deliberately separate from the historical SNA pipeline:

* It reads NO historical data files (``data/skyguard_cleaned_data.csv``,
  ``data/sna/**`` are untouched by design - this package never imports them).
* It writes ONLY to its own SQLite store under ``data/live/``.
* It exposes three additive read-only endpoints under ``/api/live/*`` that do
  not change any existing API contract.

Source: Aviation Weather Center METAR API (no API key), documented at
https://aviationweather.gov/data/api/ - see ``backend.live.awc`` for the
verified endpoint and access rules.
"""
