"""Small, explicit unit conversion table for the pilot's supported answers."""

from __future__ import annotations

import math
import re

_UNIT_ALIASES = {'µ': "u", 'μ': "u", 'Ω': "ohm", 'Ω': "ohm", "ohms": "ohm"}
_UNITS: dict[str, tuple[str, float]] = {
    "m/s": ("speed", 1.0), "km/h": ("speed", 1 / 3.6), "cm/s": ("speed", 0.01),
    "N": ("force", 1.0), "kN": ("force", 1e3), "mN": ("force", 1e-3), "uN": ("force", 1e-6),
    "A": ("current", 1.0), "mA": ("current", 1e-3),
    "V": ("voltage", 1.0), "kV": ("voltage", 1e3), "mV": ("voltage", 1e-3),
    "ohm": ("resistance", 1.0), "kohm": ("resistance", 1e3),
    "V/m": ("electric_field", 1.0), "N/C": ("electric_field", 1.0), "kV/m": ("electric_field", 1e3),
    "Pa": ("pressure", 1.0), "kPa": ("pressure", 1e3), "MPa": ("pressure", 1e6), "bar": ("pressure", 1e5),
    "J": ("energy", 1.0), "mJ": ("energy", 1e-3), "kJ": ("energy", 1e3),
    "eV": ("energy", 1.602176634e-19), "keV": ("energy", 1.602176634e-16),
    "m": ("length", 1.0), "cm": ("length", 1e-2), "mm": ("length", 1e-3),
    "um": ("length", 1e-6), "nm": ("length", 1e-9), "pm": ("length", 1e-12),
    "s": ("time", 1.0), "ms": ("time", 1e-3), "min": ("time", 60.0),
    "Hz": ("frequency", 1.0), "kHz": ("frequency", 1e3),
    "K": ("temperature", 1.0),
}
_NUMBER_UNIT = re.compile(r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*([^\s]+)\s*$")


def normalize_unit(unit: str) -> str:
    value = unit.strip().replace(" ", "")
    for old, new in _UNIT_ALIASES.items():
        value = value.replace(old, new)
    return value


def parse_quantity(text: str) -> tuple[float, str] | None:
    """Parse one finite number followed by one supported unit token."""
    match = _NUMBER_UNIT.fullmatch(text)
    if not match:
        return None
    try:
        value = float(match.group(1))
    except ValueError:
        return None
    unit = normalize_unit(match.group(2))
    if not math.isfinite(value) or unit not in _UNITS:
        return None
    return value, unit


def convert(value: float, source_unit: str, target_unit: str) -> float | None:
    """Convert between units in the same explicitly supported dimension."""
    source = normalize_unit(source_unit)
    target = normalize_unit(target_unit)
    if source not in _UNITS or target not in _UNITS:
        return None
    source_dimension, source_scale = _UNITS[source]
    target_dimension, target_scale = _UNITS[target]
    if source_dimension != target_dimension:
        return None
    return value * source_scale / target_scale

