"""Read and validate the answer-free pilot prompt file."""

from __future__ import annotations

import json
from pathlib import Path

CONDITIONS = ("A", "B", "C")


def load_pilot_dataset(path: str | Path) -> list[dict]:
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if document.get("pilot_only") is not True or document.get("status") not in {"DRAFT_FOR_REVIEW", "APPROVED"}:
        raise ValueError("Dataset must remain marked pilot-only and draft for review")
    items = document.get("items")
    if not isinstance(items, list) or len(items) != 10:
        raise ValueError("Expected exactly 10 pilot base questions")
    ids: set[str] = set()
    question_ids: set[str] = set()
    topic_counts: dict[str, int] = {}
    for item in items:
        item_id = item.get("item_id")
        if not item_id or item_id in ids:
            raise ValueError("Missing or duplicate item_id")
        ids.add(item_id)
        topic = item.get("topic")
        topic_counts[topic] = topic_counts.get(topic, 0) + 1
        if set(item.get("conditions", {})) != set(CONDITIONS):
            raise ValueError(f"{item_id} must define conditions A, B, and C")
        for condition in CONDITIONS:
            row = item["conditions"][condition]
            question_id = row.get("question_id")
            if not question_id or question_id in question_ids:
                raise ValueError("Missing or duplicate question_id")
            question_ids.add(question_id)
            if not isinstance(row.get("prompt"), str) or not row["prompt"].strip():
                raise ValueError(f"Empty prompt in {item_id}/{condition}")
            if any(field in row for field in ("answer", "expected_value", "solution")):
                raise ValueError("Answer material must stay in the separate key file")
    if len(topic_counts) != 5 or any(count != 2 for count in topic_counts.values()):
        raise ValueError("Pilot dataset must have two base questions in each of five topics")
    return items


def load_answer_key(path: str | Path) -> dict[str, dict]:
    """Load the separately stored key and return an item-ID index."""
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if document.get("pilot_only") is not True or document.get("status") not in {"DRAFT_FOR_REVIEW", "APPROVED"}:
        raise ValueError("Answer key must remain marked pilot-only and draft for review")
    items = document.get("items")
    if not isinstance(items, list) or len(items) != 10:
        raise ValueError("Expected 10 keyed pilot base questions")
    indexed = {item.get("item_id"): item for item in items}
    if None in indexed or len(indexed) != 10:
        raise ValueError("Missing or duplicate answer-key item_id")
    if any(set(item.get("conditions", {})) != set(CONDITIONS) for item in items):
        raise ValueError("Every answer-key item must define A, B, and C")
    question_ids = [row.get("question_id") for item in items for row in item["conditions"].values()]
    if len(question_ids) != 30 or len(set(question_ids)) != 30 or any(not value for value in question_ids):
        raise ValueError("Expected 30 unique answer-key question IDs")
    return indexed

