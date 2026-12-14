"""Measurement parsing, validation and derived-humidity maths for live METARs.

Labels matter here, and this module enforces them:

* ``rh_pct`` is always DERIVED from temperature and dew point with the Magnus
  approximation - AWC METAR records do not carry a measured relative humidity.
* ``qnh_hpa`` is the METAR Q-group (altimeter setting / QNH, hPa) - it is
  NOT raw station pressure and is never labelled as such.
* Missing or physically invalid values become ``None``. They are never
  replaced with zero, never interpolated, never forward-filled.

The plausibility envelopes are engineering screening limits consistent with
``src.config.PLAUSIBILITY_LIMITS`` (temp/pres) used by the historical
pipeline; they reject physically impossible readings only.
"""

from __future__ import annotations

import math
from typing import Any

TEMP_LIMITS = (-40.0, 55.0)   # degC - matches historical plausibility limits
DEWP_LIMITS = (-50.0, 55.0)   # degC - dew point, slightly wider cold end
QNH_LIMITS = (870.0, 1085.0)  # hPa  - matches historical plausibility limits
WIND_SPEED_LIMITS = (0.0, 200.0)   # knots
VISIBILITY_LIMITS = (0.0, 50.0)    # statute miles (AWC reports miles)


def clean_value(value: Any, limits: tuple[float, float]) -> float | None:
    """Return a finite float inside *limits*, else ``None``.

    Rejection (rather than clamping) is deliberate: a physically invalid
    reading must disappear, not be silently reshaped into a plausible one.
    ``None`` is never coerced to 0.
    """
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    lo, hi = limits
    if number < lo or number > hi:
        return None
    return number


def derive_rh_pct(temp_c: float | None, dewp_c: float | None) -> float | None:
    """Relative humidity (%) from T and Td via the Magnus approximation.

        RH = 100 * exp( (17.625 * Td / (243.04 + Td))
                      - (17.625 * T  / (243.04 + T)) )

    Valid results are clamped to 0-100 %. Returns ``None`` when either input
    is missing - a DERIVED value must never be invented from partial input.
    """
    if temp_c is None or dewp_c is None:
        return None
    try:
        rh = 100.0 * math.exp(
            (17.625 * dewp_c / (243.04 + dewp_c))
            - (17.625 * temp_c / (243.04 + temp_c))
        )
    except (ValueError, OverflowError, ZeroDivisionError):
        return None
    if not math.isfinite(rh):
        return None
    return max(0.0, min(100.0, rh))
