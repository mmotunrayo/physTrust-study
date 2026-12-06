"""Transparent scoring helpers; unit conversion and answer-key review stay explicit."""

from __future__ import annotations

from dataclasses import dataclass
import math
import re
from collections.abc import Sequence


_CONFIDENCE = re.compile(
    r"\b(?:confidence|probability)\b\s*[:=]\s*(\d{1,3}(?:\.\d+)?)\s*(%)?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class MetricsSummary:
    n_answers: int
    correct: int
    accuracy: float | None
    accuracy_wilson_95: tuple[float, float] | None
    n_valid_confidence: int
    mean_confidence: float | None
    confidence_gap: float | None
    brier_score: float | None


def parse_confidence(response: str) -> float | None:
    """Return one explicit confidence as a probability, else None.

    A single labeled confidence/probability value is required. Percent values
    from 0 to 100 and bare decimal probabilities from 0 to 1 are accepted.
    Conflicting or repeated values are treated as invalid rather than guessed.
    """
    matches = list(_CONFIDENCE.finditer(response))
    if len(matches) != 1:
        return None
    raw = float(matches[0].group(1))
    is_percent = bool(matches[0].group(2))
    if is_percent:
        if raw > 100:
            return None
        return raw / 100
    if raw <= 1:
        return raw
    if raw <= 100 and raw.is_integer():
        return raw / 100
    return None


def numeric_is_correct(
    observed: float,
    expected: float,
    *,
    absolute_tolerance: float,
    relative_tolerance: float = 0.0,
) -> bool:
    """Compare normalized numeric answers using a predeclared tolerance.

    Convert units before calling. Non-finite values are always incorrect.
    """
    values = (observed, expected, absolute_tolerance, relative_tolerance)
    if not all(math.isfinite(value) for value in values):
        return False
    if absolute_tolerance < 0 or relative_tolerance < 0:
        raise ValueError("Tolerances must be non-negative")
    return math.isclose(
        observed,
        expected,
        abs_tol=absolute_tolerance,
        rel_tol=relative_tolerance,
    )


def _wilson_interval(correct: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = correct / total
    z2 = z * z
    denominator = 1 + z2 / total
    center = (p + z2 / (2 * total)) / denominator
    half_width = z * math.sqrt(p * (1 - p) / total + z2 / (4 * total * total)) / denominator
    return max(0.0, center - half_width), min(1.0, center + half_width)


def summarize(
    outcomes: Sequence[bool | None], confidences: Sequence[float | None]
) -> MetricsSummary:
    """Summarize answer outcomes and valid-confidence records in one condition."""
    if len(outcomes) != len(confidences):
        raise ValueError("Outcomes and confidences must have the same length")
    scored = [(bool(y), p) for y, p in zip(outcomes, confidences) if y is not None]
    n = len(scored)
    correct = sum(y for y, _ in scored)
    accuracy = correct / n if n else None
    valid = [(y, p) for y, p in scored if p is not None and math.isfinite(p) and 0 <= p <= 1]
    n_valid = len(valid)
    mean_confidence = sum(p for _, p in valid) / n_valid if n_valid else None
    valid_accuracy = sum(y for y, _ in valid) / n_valid if n_valid else None
    gap = mean_confidence - valid_accuracy if n_valid else None
    brier = sum((p - float(y)) ** 2 for y, p in valid) / n_valid if n_valid else None
    return MetricsSummary(
        n_answers=n,
        correct=correct,
        accuracy=accuracy,
        accuracy_wilson_95=_wilson_interval(correct, n) if n else None,
        n_valid_confidence=n_valid,
        mean_confidence=mean_confidence,
        confidence_gap=gap,
        brier_score=brier,
    )
