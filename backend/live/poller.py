"""Managed background polling of AWC METARs for the FastAPI lifecycle.

Behaviour required by the live-weather spec (Phase 1):

* Started from FastAPI's ``lifespan`` hook, stopped cleanly on shutdown.
* Startup is NEVER blocked: the first fetch runs inside the task, and an AWC
  outage only affects the status endpoint, not the app.
* ``start()`` is idempotent - a second call cannot create a duplicate task.
* Sensible timeouts, and backoff when rate-limited (429) or unavailable
  (5xx / network errors): interval doubles per consecutive failure up to 1 h.
* Missing readings are never fabricated; failures are recorded as status.
* Poll cadence: default every 10 minutes (env ``SKYGUARD_LIVE_POLL_SECONDS``,
  minimum 60 s) - one batched request, far below AWC's 100 req/min limit.
* ``SKYGUARD_LIVE_ENABLED=0`` disables polling entirely (used by tests).
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime, timedelta, timezone
from typing import Any

from .awc import AwcClient
from .store import LiveStore, StoreError, get_store

DEFAULT_INTERVAL_SECONDS = 600.0  # ~10 minutes
MIN_INTERVAL_SECONDS = 60.0
MAX_BACKOFF_SECONDS = 3600.0


def _iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _env_enabled() -> bool:
    return os.environ.get("SKYGUARD_LIVE_ENABLED", "1").strip().lower() not in {
        "0",
        "false",
        "no",
        "off",
    }


def _env_interval() -> float:
    raw = os.environ.get("SKYGUARD_LIVE_POLL_SECONDS", "")
    try:
        seconds = float(raw) if raw else DEFAULT_INTERVAL_SECONDS
    except ValueError:
        return DEFAULT_INTERVAL_SECONDS
    return max(seconds, MIN_INTERVAL_SECONDS)


class LivePoller:
    """Owns the polling task, fetch/store execution, and status reporting."""

    def __init__(
        self,
        client: AwcClient | None = None,
        store: LiveStore | None = None,
        interval: float = DEFAULT_INTERVAL_SECONDS,
        enabled: bool | None = None,
    ) -> None:
        self.interval = interval
        self.enabled = _env_enabled() if enabled is None else enabled
        self._client = client
        self._store = store
        self._task: asyncio.Task[None] | None = None
        # status fields (written from the polling thread / loop, read by API):
        self._last_attempt: datetime | None = None
        self._last_success: datetime | None = None
        self._last_failure_at: datetime | None = None
        self._last_error: str | None = None
        self._last_error_at: datetime | None = None
        self._consecutive_failures = 0
        self._last_inserted = 0
        self._next_poll_at: datetime | None = None

    # -- lifecycle --------------------------------------------------------
    @property
    def running(self) -> bool:
        return self._task is not None and not self._task.done()

    def start(self) -> bool:
        """Start polling. Idempotent: never creates a duplicate task."""
        if not self.enabled or self.running:
            return False
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return False  # no event loop here; lifespan always provides one
        self._task = loop.create_task(self._run())
        return True

    async def stop(self) -> None:
        """Cancel the polling task and wait for it to finish (idempotent)."""
        task = self._task
        self._task = None
        self._next_poll_at = None
        if task is not None and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            except Exception:  # a poller shutdown must never propagate
                pass

    # -- loop -------------------------------------------------------------
    async def _run(self) -> None:
        while True:
            await self._execute_once()
            delay = self._next_interval()
            self._next_poll_at = datetime.now(timezone.utc) + timedelta(seconds=delay)
            await asyncio.sleep(delay)

    async def _execute_once(self) -> None:
        """One fetch+store cycle. Never raises."""
        self._last_attempt = datetime.now(timezone.utc)
        try:
            await asyncio.to_thread(self._fetch_and_store)
        except Exception as exc:  # absolute safety net
            self._record_failure(f"unexpected ingestion error: {type(exc).__name__}: {exc}")

    def _fetch_and_store(self) -> None:
        """Runs in a worker thread (httpx sync + sqlite are blocking)."""
        if self._client is None:
            self._client = AwcClient()
        result = self._client.fetch_latest()
        if not result.ok:
            self._record_failure(result.error or "unknown fetch failure")
            return
        try:
            store = self._store if self._store is not None else get_store()
            inserted = store.insert_observations(result.observations)
        except StoreError as exc:
            self._record_failure(f"live store error: {exc}")
            return
        self._record_success(result.fetched_at or _iso(datetime.now(timezone.utc)) or "", inserted)

    def _record_success(self, succeeded_at: str, inserted: int) -> None:
        now = datetime.now(timezone.utc)
        self._last_success = now
        self._last_error = None
        self._last_error_at = None
        self._consecutive_failures = 0
        self._last_inserted = inserted

    def _record_failure(self, message: str) -> None:
        now = datetime.now(timezone.utc)
        self._consecutive_failures += 1
        self._last_failure_at = now
        self._last_error = message
        self._last_error_at = now

    def _next_interval(self) -> float:
        """Base interval, doubling per consecutive failure up to 1 hour."""
        if self._consecutive_failures <= 0:
            return self.interval
        return min(
            self.interval * (2 ** min(self._consecutive_failures, 6)),
            MAX_BACKOFF_SECONDS,
        )

    # -- status -----------------------------------------------------------
    def status(self, now: datetime | None = None) -> dict[str, Any]:
        """Snapshot for ``GET /api/live/status`` (never raises)."""
        now = now or datetime.now(timezone.utc)
        next_in: float | None = None
        if self.running and self._next_poll_at is not None:
            next_in = max(0.0, (self._next_poll_at - now).total_seconds())
        if self._last_attempt is None:
            reachable: bool | None = None
        else:
            reachable = self._last_success is not None and self._last_success >= self._last_attempt
        return {
            "service": "awc_metar_ingestion",
            "enabled": self.enabled,
            "running": self.running,
            "poll_interval_seconds": self.interval,
            "next_poll_in_seconds": next_in,
            "last_attempt": _iso(self._last_attempt),
            "last_success": _iso(self._last_success),
            "last_failure_at": _iso(self._last_failure_at),
            "last_error": (
                {"at": _iso(self._last_error_at), "message": self._last_error}
                if self._last_error
                else None
            ),
            "consecutive_failures": self._consecutive_failures,
            "last_inserted_count": self._last_inserted,
            "source_reachable": reachable,
        }


# Process-wide singleton used by the FastAPI lifespan hook.
live_poller = LivePoller(interval=_env_interval())
