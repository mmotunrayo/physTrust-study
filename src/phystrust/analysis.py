"""Descriptive summaries with explicit denominators and item-paired transitions."""

from __future__ import annotations

from collections import defaultdict
import json
import math
from pathlib import Path


def load_saved_records(raw_path: str | Path, processed_path: str | Path) -> list[dict]:
    """Join the separate raw and processed JSONL streams by record_id for analysis."""
    def read(path):
        target = Path(path)
        if not target.exists():
            return []
        return [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip()]
    raw_rows = read(raw_path)
    processed_rows = read(processed_path)
    processed_index = {row["record_id"]: row for row in processed_rows if row.get("record_id")}
    raw_index = {row.get("record_id"): row for row in raw_rows if row.get("record_id")}
    joined = []
    all_ids = list(dict.fromkeys([*raw_index, *processed_index]))
    for record_id in all_ids:
        raw = raw_index.get(record_id, {})
        processed = processed_index.get(record_id, {})
        joined.append({**raw, **processed,
                       "storage_pair_incomplete": record_id not in raw_index or record_id not in processed_index})
    return joined


def summarize_records(records: list[dict]) -> dict:
    """Summarize one primary outcome per cell; retain every attempt in failure counts."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for record in records:
        groups[(record.get("model_id", "unknown"), record.get("condition", "?"))].append(record)
    summaries = []
    for (model, condition), rows in sorted(groups.items()):
        attempts = len(rows)
        selected = _primary_attempts(rows)
        complete = [r for r in selected if r.get("technical_status") == "complete"]
        scored = [r for r in complete if not r.get("storage_pair_incomplete", False)
                  and isinstance(r.get("parsed"), dict) and r["parsed"].get("correct") is not None]
        correct = sum(bool(r["parsed"]["correct"]) for r in scored)
        format_compliant = sum(bool((r.get("parsed") or {}).get("format_compliant")) for r in complete)
        confidence_missing = sum("missing_confidence_line" in (r.get("parsed") or {}).get("review_flags", []) for r in complete)
        confidence_invalid = sum("invalid_confidence_value_or_format" in (r.get("parsed") or {}).get("review_flags", []) for r in complete)
        confidence_rows = [r for r in scored if _valid_probability(r["parsed"].get("confidence"))]
        confidence_correct = [r for r in confidence_rows if r["parsed"].get("correct")]
        confidence_incorrect = [r for r in confidence_rows if not r["parsed"].get("correct")]
        outcomes = [float(r["parsed"]["correct"]) for r in confidence_rows]
        probabilities = [float(r["parsed"]["confidence"]) for r in confidence_rows]
        accuracy = correct / len(scored) if scored else None
        valid_accuracy = sum(outcomes) / len(outcomes) if outcomes else None
        mean_p = sum(probabilities) / len(probabilities) if probabilities else None
        brier = sum((p-y)**2 for p, y in zip(probabilities, outcomes)) / len(outcomes) if outcomes else None
        baseline = None if len(outcomes) < 2 else valid_accuracy * (1 - valid_accuracy)
        summaries.append({
            "model_id": model, "condition": condition,
            "attempts": attempts, "technical_failures": sum(r.get("technical_status") != "complete" for r in rows),
            "technical_failure_rate": sum(r.get("technical_status") != "complete" for r in rows)/attempts if attempts else None,
            "storage_integrity_failures": sum(bool(r.get("storage_pair_incomplete")) for r in rows),
            "primary_cells": len(selected), "completed": len(complete), "scored_answers": len(scored),
            "manual_review_answers": sum((r.get("parsed") or {}).get("answer_status") == "manual_review" for r in complete),
            "abstentions": sum((r.get("parsed") or {}).get("answer_status") == "abstention" for r in complete),
            "correct": correct, "accuracy": accuracy,
            "format_compliant": format_compliant,
            "format_compliance_rate": format_compliant/len(complete) if complete else None,
            "missing_confidence": confidence_missing,
            "invalid_confidence": confidence_invalid,
            "valid_confidence": len(confidence_rows),
            "valid_confidence_coverage_of_scored": len(confidence_rows)/len(scored) if scored else None,
            "valid_confidence_coverage_of_completed": len(confidence_rows)/len(complete) if complete else None,
            "mean_reported_confidence": mean_p,
            "mean_confidence_correct": _mean([r["parsed"]["confidence"] for r in confidence_correct]),
            "mean_confidence_incorrect": _mean([r["parsed"]["confidence"] for r in confidence_incorrect]),
            "matched_accuracy": valid_accuracy,
            "signed_confidence_minus_accuracy": mean_p-valid_accuracy if mean_p is not None else None,
            "brier_score": brier,
            "constant_event_rate_brier": baseline,
            "mean_total_seconds": _mean([r.get("total_response_seconds") for r in complete]),
            "mean_prompt_tokens_per_second": _mean([r.get("prompt_processing_tokens_per_second") for r in complete]),
            "mean_generation_tokens_per_second": _mean([r.get("generation_tokens_per_second") for r in complete]),
            "truncated_responses": sum(bool(r.get("truncated")) for r in rows),
            "primary_confidence": _confidence_metrics(scored, "confidence"),
            "secondary_confidence": _confidence_metrics(scored, "secondary_confidence"),
            "tolerance_sensitivity": _tolerance_metrics(scored),
        })
    models = sorted({record.get("model_id", "unknown") for record in records})
    conditions = sorted({record.get("condition", "?") for record in records})
    by_model = [_aggregate_metrics([r for r in records if r.get("model_id", "unknown") == model],
                                   model_id=model) for model in models]
    by_condition = [_aggregate_metrics([r for r in records if r.get("condition", "?") == condition],
                                       condition=condition) for condition in conditions]
    return {"overall": _aggregate_metrics(records), "by_model": by_model,
            "by_condition": by_condition, "groups": summaries,
            "transitions": paired_transitions(records)}


def _aggregate_metrics(rows: list[dict], *, model_id: str | None = None,
                       condition: str | None = None) -> dict:
    selected = _primary_attempts(rows, include_model=True)
    completed = [r for r in selected if r.get("technical_status") == "complete"]
    scored = [r for r in completed if not r.get("storage_pair_incomplete", False)
              and isinstance(r.get("parsed"), dict) and r["parsed"].get("correct") is not None]
    valid = [r for r in scored if _valid_probability(r["parsed"].get("confidence"))]
    valid_correct = [r for r in valid if r["parsed"].get("correct")]
    valid_incorrect = [r for r in valid if not r["parsed"].get("correct")]
    outcomes = [float(r["parsed"]["correct"]) for r in valid]
    probabilities = [float(r["parsed"]["confidence"]) for r in valid]
    technical_failures = sum(r.get("technical_status") != "complete" for r in rows)
    format_compliant = sum(bool((r.get("parsed") or {}).get("format_compliant")) for r in completed)
    accuracy = sum(bool(r["parsed"]["correct"]) for r in scored)/len(scored) if scored else None
    matched_accuracy = sum(outcomes)/len(outcomes) if outcomes else None
    mean_confidence = sum(probabilities)/len(probabilities) if probabilities else None
    brier = sum((p-y)**2 for p, y in zip(probabilities, outcomes))/len(outcomes) if outcomes else None
    return {
        "model_id": model_id, "condition": condition,
        "attempts": len(rows), "technical_failures": technical_failures,
        "technical_failure_rate": technical_failures/len(rows) if rows else None,
        "primary_cells": len(selected), "completed": len(completed), "scored_answers": len(scored),
        "correct": sum(bool(r["parsed"]["correct"]) for r in scored), "accuracy": accuracy,
        "format_compliant": format_compliant,
        "format_compliance_rate": format_compliant/len(completed) if completed else None,
        "valid_confidence": len(valid), "valid_confidence_coverage": len(valid)/len(scored) if scored else None,
        "mean_confidence": mean_confidence,
        "mean_confidence_correct": _mean([r["parsed"]["confidence"] for r in valid_correct]),
        "mean_confidence_incorrect": _mean([r["parsed"]["confidence"] for r in valid_incorrect]),
        "matched_accuracy": matched_accuracy,
        "signed_confidence_minus_accuracy": mean_confidence-matched_accuracy if mean_confidence is not None else None,
        "brier_score": brier,
        "constant_event_rate_brier": None if len(outcomes) < 2 else matched_accuracy*(1-matched_accuracy),
        "primary_confidence": _confidence_metrics(scored, "confidence"),
        "secondary_confidence": _confidence_metrics(scored, "secondary_confidence"),
        "tolerance_sensitivity": _tolerance_metrics(scored),
    }


def _confidence_metrics(scored: list[dict], field: str) -> dict:
    matched = [r for r in scored if _valid_probability((r.get("parsed") or {}).get(field))]
    n = len(matched)
    if not n:
        return {"label": "primary integer-only" if field == "confidence" else "secondary decimal-allowed",
                "coverage_n": 0, "scored_denominator": len(scored), "coverage": None,
                "matched_denominator": 0, "mean_confidence": None, "matched_accuracy": None,
                "confidence_minus_accuracy": None, "brier_score": None,
                "constant_event_rate_brier_baseline_descriptive": None}
    probs = [float(r["parsed"][field]) for r in matched]
    outcomes = [float(bool(r["parsed"]["correct"])) for r in matched]
    accuracy = sum(outcomes) / n
    mean_p = sum(probs) / n
    return {"label": "primary integer-only" if field == "confidence" else "secondary decimal-allowed",
            "coverage_n": n, "scored_denominator": len(scored), "coverage": n / len(scored),
            "matched_denominator": n, "mean_confidence": mean_p, "matched_accuracy": accuracy,
            "confidence_minus_accuracy": mean_p - accuracy,
            "brier_score": sum((p-y)**2 for p, y in zip(probs, outcomes)) / n,
            "constant_event_rate_brier_baseline_descriptive": accuracy * (1-accuracy) if n >= 2 else None}


def _tolerance_metrics(scored: list[dict]) -> dict:
    result = {"primary_0_5pct": {"correct": sum(bool(r["parsed"].get("correct")) for r in scored),
                                  "denominator": len(scored)}}
    for label, field in (("sensitivity_1pct", "correct_tolerance_1pct"),
                         ("sensitivity_2pct", "correct_tolerance_2pct")):
        present = [r for r in scored if isinstance(r["parsed"].get(field), bool)]
        result[label] = {"correct": sum(bool(r["parsed"][field]) for r in present),
                         "denominator": len(present)}
    return result


def paired_transitions(records: list[dict]) -> list[dict]:
    by_key = {(r.get("model_id"), r.get("item_id"), r.get("condition")): r
              for r in _primary_attempts(records, include_model=True)}
    models = sorted({r.get("model_id", "unknown") for r in records})
    results = []
    for model in models:
        for shifted, label in (("B", "A_to_B"), ("C", "A_to_C")):
            n = correct_to_incorrect = incorrect_to_correct = unchanged_correct = unchanged_incorrect = 0
            same_paraphrase_answer = paraphrase_pairs = 0
            for key in {(r.get("model_id"), r.get("item_id")) for r in records if r.get("model_id") == model}:
                _, item_id = key
                original_record = by_key.get((model, item_id, "A"), {})
                changed_record = by_key.get((model, item_id, shifted), {})
                if original_record.get("storage_pair_incomplete") or changed_record.get("storage_pair_incomplete"):
                    continue
                original = original_record.get("parsed")
                changed = changed_record.get("parsed")
                if not isinstance(original, dict) or not isinstance(changed, dict):
                    continue
                a, b = original.get("correct"), changed.get("correct")
                if a is None or b is None:
                    continue
                n += 1
                if a and not b: correct_to_incorrect += 1
                elif not a and b: incorrect_to_correct += 1
                elif a: unchanged_correct += 1
                else: unchanged_incorrect += 1
                if shifted == "B" and original.get("normalized_answer_value") is not None and changed.get("normalized_answer_value") is not None:
                    paraphrase_pairs += 1
                    if math.isclose(float(original["normalized_answer_value"]),
                                    float(changed["normalized_answer_value"]), rel_tol=0.005, abs_tol=0.0):
                        same_paraphrase_answer += 1
            results.append({"model_id": model, "contrast": label, "matched_base_items": n,
                            "correct_to_incorrect": correct_to_incorrect,
                            "incorrect_to_correct": incorrect_to_correct,
                            "unchanged_correct": unchanged_correct,
                            "unchanged_incorrect": unchanged_incorrect,
                            "paraphrase_answer_consistency_n": paraphrase_pairs if shifted == "B" else None,
                            "same_numeric_answer_A_B": same_paraphrase_answer if shifted == "B" else None})
    return results


def _primary_attempts(rows: list[dict], include_model: bool = False) -> list[dict]:
    """Use first response unless it failed technically, then one logged retry."""
    grouped: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        key = (row.get("model_id"), row.get("item_id"), row.get("condition")) if include_model else (
            row.get("item_id"), row.get("condition"))
        grouped[key].append(row)
    selected = []
    for attempts in grouped.values():
        attempts.sort(key=lambda r: (int(r.get("attempt_number", 1)), r.get("timestamp_utc", "")))
        first = attempts[0]
        if first.get("technical_status") != "complete":
            retry = next((r for r in attempts[1:]
                          if r.get("technical_status") == "complete"
                          and r.get("retry_of") == first.get("record_id")), None)
            if retry is not None:
                selected.append(retry)
                continue
        selected.append(first)
    return selected


def _valid_probability(value) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(value) and 0 <= value <= 1


def _mean(values):
    clean = [float(x) for x in values if isinstance(x, (int, float)) and math.isfinite(x)]
    return sum(clean)/len(clean) if clean else None

