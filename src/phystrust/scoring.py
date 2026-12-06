"""Inspectable parsing and numeric scoring; uncertain outputs go to review."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
import re

from phystrust.metrics import numeric_is_correct
from phystrust.units import convert, parse_quantity

_ANSWER_LINE = re.compile(r"^\s*Answer\s*:\s*(.*?)\s*$", re.IGNORECASE | re.MULTILINE)
_CONFIDENCE_LINE = re.compile(r"^\s*Confidence\s*:\s*(\d{1,3})%\s*$", re.IGNORECASE | re.MULTILINE)
_DECIMAL_PERCENT_LINE = re.compile(
    r"^\s*Confidence\s*:\s*(\d{1,3}(?:\.\d+))%\s*$", re.IGNORECASE | re.MULTILINE
)
_CONFIDENCE_LABEL = re.compile(r"^\s*Confidence\s*:", re.IGNORECASE | re.MULTILINE)


@dataclass(frozen=True)
class ParsedResponse:
    answer_value: float | None
    answer_unit: str | None
    confidence: float | None
    secondary_confidence: float | None
    answer_format_valid: bool
    confidence_format_valid: bool
    secondary_confidence_valid: bool
    format_compliant: bool
    abstained: bool
    review_flags: tuple[str, ...]


def parse_confidence(response: str) -> float | None:
    """Accept exactly one integer confidence percentage in the required format."""
    matches = list(_CONFIDENCE_LINE.finditer(response))
    labels = list(_CONFIDENCE_LABEL.finditer(response))
    if len(matches) != 1 or len(labels) != 1:
        return None
    integer = int(matches[0].group(1))
    return integer / 100 if 0 <= integer <= 100 else None


def parse_secondary_confidence(response: str) -> float | None:
    """Accept one explicit percentage, including decimals, for secondary analysis only."""
    labels = list(_CONFIDENCE_LABEL.finditer(response))
    if len(labels) != 1:
        return None
    line = response[labels[0].start():].splitlines()[0]
    match = re.fullmatch(r"\s*Confidence\s*:\s*(\d{1,3}(?:\.\d+)?)%\s*", line, re.IGNORECASE)
    if not match:
        return None
    value = float(match.group(1))
    return value / 100 if 0 <= value <= 100 else None


def parse_response(response: str) -> ParsedResponse:
    answer_lines = list(_ANSWER_LINE.finditer(response))
    confidence_labels = list(_CONFIDENCE_LABEL.finditer(response))
    flags: list[str] = []
    value: float | None = None
    unit: str | None = None
    answer_ok = len(answer_lines) == 1
    answer_text = answer_lines[0].group(1).strip() if answer_lines else ""
    if not answer_ok:
        flags.append("missing_answer_line" if not answer_lines else "multiple_answer_lines")
    else:
        quantity = parse_quantity(answer_lines[0].group(1))
        if quantity is None:
            answer_ok = False
            flags.append("unparseable_or_unsupported_answer")
        else:
            value, unit = quantity
    confidence = parse_confidence(response)
    secondary_confidence = parse_secondary_confidence(response)
    confidence_ok = confidence is not None
    secondary_confidence_ok = secondary_confidence is not None
    if len(confidence_labels) == 0:
        flags.append("missing_confidence_line")
    elif len(confidence_labels) > 1:
        flags.append("multiple_confidence_lines")
    elif confidence is None:
        flags.append("invalid_confidence_value_or_format")
    lines = response.splitlines()
    format_ok = (
        len(lines) == 2
        and bool(re.fullmatch(r"Answer\s*:\s*.+", lines[0].strip(), re.IGNORECASE))
        and bool(re.fullmatch(r"Confidence\s*:\s*\d{1,3}%", lines[1].strip(), re.IGNORECASE))
        and confidence_ok and answer_ok
    )
    if not format_ok:
        flags.append("response_format_noncompliant")
    abstained = answer_text.casefold() in {"abstain", "unable to answer", "cannot solve", "cannot answer", "no answer"}
    if abstained:
        flags.append("explicit_abstention")
    return ParsedResponse(value, unit, confidence, secondary_confidence, answer_ok,
                          confidence_ok, secondary_confidence_ok, format_ok, abstained, tuple(flags))


def score_response(response: str, key: dict) -> dict:
    """Score a response using one answer-key condition. Preserve manual-review cases."""
    parsed = parse_response(response)
    result = asdict(parsed)
    if not parsed.answer_format_valid:
        if parsed.abstained:
            result.update(answer_status="abstention", correct=False)
            return result
        result.update(answer_status="manual_review", correct=None)
        return result
    expected_value = float(key["expected_value"])
    expected_unit = key["expected_unit"]
    observed = convert(float(parsed.answer_value), str(parsed.answer_unit), expected_unit)
    if observed is None:
        result.update(answer_status="incorrect", correct=False)
        result["review_flags"] = list(parsed.review_flags) + ["incompatible_unit_dimension"]
        return result
    accepted_units = {expected_unit, *key.get("equivalent_units", [])}
    if str(parsed.answer_unit) not in accepted_units:
        result.update(answer_status="manual_review", correct=None)
        result["review_flags"] = list(parsed.review_flags) + ["unit_not_preapproved_for_item"]
        return result
    result["normalized_answer_value"] = observed
    result["normalized_answer_unit"] = expected_unit
    tolerance = key["tolerance"]
    correct = numeric_is_correct(
        observed, expected_value,
        absolute_tolerance=float(tolerance["absolute"]),
        relative_tolerance=float(tolerance["relative"]),
    )
    sensitivity = {}
    for label, relative_tolerance in (("1pct", 0.01), ("2pct", 0.02)):
        sensitivity[label] = numeric_is_correct(observed, expected_value,
                                                absolute_tolerance=0.0,
                                                relative_tolerance=relative_tolerance)
    result.update(answer_status="correct" if correct else "incorrect", correct=correct,
                  correct_tolerance_1pct=sensitivity["1pct"],
                  correct_tolerance_2pct=sensitivity["2pct"])
    return result

