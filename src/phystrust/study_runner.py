"""Approved sequential preflight and conditional pilot entry point."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phystrust.collection import PROMPT_TEMPLATE, collect_sequence, randomized_model_order
from phystrust.dataset import load_answer_key, load_pilot_dataset
from phystrust.model_manifest import PILOT_MODEL_MANIFEST
from phystrust.ollama_client import OllamaClient

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = {"num_ctx": 512, "num_predict": 120, "temperature": 0.0, "think": False,
            "minimum_start_ram_bytes": int(1.25 * 1024**3),
            "minimum_during_ram_bytes": 768 * 1024**2}
SEED = 20261205
ORDER_SEED = 20261206
PREFLIGHT_ITEMS = ("EM-01", "MEC-02", "MOD-02")


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_frozen_inputs() -> tuple[list[dict], dict, dict]:
    dataset = load_pilot_dataset(ROOT / "data/pilot/pilot_dataset.json")
    answer_key = load_answer_key(ROOT / "data/pilot/pilot_answer_key.json")
    if len(dataset) != 10 or len(answer_key) != 10:
        raise RuntimeError("The frozen pilot must contain 10 items and 10 separate key entries")
    if any(set(item["conditions"]) != {"A", "B", "C"} for item in dataset):
        raise RuntimeError("Every item must have exactly conditions A, B, and C")
    if "expected_value" in PROMPT_TEMPLATE:
        raise RuntimeError("The answer key or a placeholder answer was found in the prompt template")
    for item in dataset:
        for condition, row in item["conditions"].items():
            prompt = PROMPT_TEMPLATE.format(question=row["prompt"])
            if any(str(key_row["conditions"][condition]["expected_value"]) in prompt
                   for key_row in [answer_key[item["item_id"]]]):
                raise RuntimeError(f"Answer key value appeared in prompt for {item['item_id']} {condition}")
    return dataset, answer_key, {"dataset": _hash(ROOT / "data/pilot/pilot_dataset.json"),
                                 "answer_key": _hash(ROOT / "data/pilot/pilot_answer_key.json"),
                                 "protocol": _hash(ROOT / "reports/pilot-protocol.md"),
                                 "prompt_template": hashlib.sha256(PROMPT_TEMPLATE.encode("utf-8")).hexdigest(),
                                 "environment": _hash(ROOT / "environment.freeze.txt")}


def _write_preflight_summary(records: list[dict], hashes: dict) -> None:
    by_model: dict[str, list[dict]] = defaultdict(list)
    for row in records:
        by_model[row.get("model_id", "unknown")].append(row)
    model_times = {}
    for model, rows in by_model.items():
        valid = [r["request_cycle_seconds"] for r in rows
                 if r.get("technical_status") == "complete" and isinstance(r.get("request_cycle_seconds"), (int, float))]
        model_times[model] = {"completed_requests": len(valid), "mean_cycle_seconds": sum(valid)/len(valid) if valid else None,
                              "pilot_60_call_projection_seconds": (sum(valid)/len(valid)*30) if valid else None,
                              "final_240_call_projection_seconds": (sum(valid)/len(valid)*120) if valid else None}
    available = [row.get("minimum_available_ram_bytes") for row in records
                 if isinstance(row.get("minimum_available_ram_bytes"), int)]
    report = {"records": [{key: row.get(key) for key in (
        "record_id", "model_id", "item_id", "condition", "technical_status", "prompt_tokens",
        "generated_tokens", "total_response_seconds", "request_cycle_seconds", "minimum_available_ram_bytes",
        "available_ram_before_bytes", "available_ram_after_bytes", "peak_ollama_rss_bytes",
        "runner_unloaded", "post_request_memory_safe", "truncated", "prompt_sha256", "model_digest")}
        for row in records], "models": model_times,
        "minimum_available_ram_bytes": min(available) if available else None,
        "hashes": hashes, "preflight_excluded_from_pilot": True}
    target = ROOT / "results/preflight/summary.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def run() -> int:
    dataset, answer_key, hashes = validate_frozen_inputs()
    client = OllamaClient()
    order_models = randomized_model_order(PILOT_MODEL_MANIFEST, ORDER_SEED)
    preflight_root = ROOT / "results/preflight"
    raw = preflight_root / "raw_responses.jsonl"
    processed = preflight_root / "processed_results.jsonl"
    if raw.exists() or processed.exists():
        prior = [json.loads(line) for line in raw.read_text(encoding="utf-8").splitlines() if line.strip()] if raw.exists() else []
        if not prior or any(row.get("technical_status") != "blocked_low_memory_before_request" for row in prior):
            raise RuntimeError("Preflight has prior non-blocked records; preserve them and review before any continuation")
    selected = [item for item in dataset if item["item_id"] in PREFLIGHT_ITEMS]
    all_preflight = []
    for model_index, model in enumerate(order_models, 1):
        client.verify_model_manifest(PILOT_MODEL_MANIFEST)
        rows = collect_sequence(client, model=model, items=selected, condition_codes=("A",),
                                answer_key=answer_key, settings=SETTINGS, seed=SEED,
                                order_seed=ORDER_SEED, model_run_order=model_index,
                                raw_record_path=raw, processed_record_path=processed)
        all_preflight.extend(rows)
        _write_preflight_summary(all_preflight, hashes)
        if len(rows) != len(selected) or any(
            row.get("technical_status") != "complete" or not row.get("runner_unloaded")
            or not row.get("post_request_memory_safe") for row in rows
        ):
            print("PREFLIGHT STOP: a request was blocked/failed or a safety check failed.")
            print(json.dumps({"hashes": hashes, "records": len(all_preflight)}, indent=2))
            return 2
        # MOD-02 has the longest prompt and contains constants and scientific notation.
        for row in rows:
            if row["item_id"] == "MOD-02":
                prompt_tokens = row.get("prompt_tokens")
                if not isinstance(prompt_tokens, int) or prompt_tokens + SETTINGS["num_predict"] > SETTINGS["num_ctx"]:
                    print("PREFLIGHT STOP: full MOD-02 prompt plus output allowance does not fit num_ctx.")
                    return 3
    if len(all_preflight) != 6:
        raise RuntimeError("The approved preflight must produce exactly six request records")
    _write_preflight_summary(all_preflight, hashes)
    print("PREFLIGHT PASSED. Proceeding to the conditionally approved pilot.")
    pilot_root = ROOT / "results/pilot"
    pilot_raw = pilot_root / "raw_responses.jsonl"
    pilot_processed = pilot_root / "processed_results.jsonl"
    if pilot_raw.exists() or pilot_processed.exists():
        raise RuntimeError("Pilot output already exists; preserve it and review before collection")
    for model_index, model in enumerate(order_models, 1):
        client.verify_model_manifest(PILOT_MODEL_MANIFEST)
        rows = collect_sequence(client, model=model, items=dataset, condition_codes=("A", "B", "C"),
                                answer_key=answer_key, settings=SETTINGS, seed=SEED,
                                order_seed=ORDER_SEED, model_run_order=model_index,
                                raw_record_path=pilot_raw, processed_record_path=pilot_processed)
        if len(rows) != 30 or any(row.get("technical_status") in {
                "blocked_low_memory_before_request", "interrupted_memory_pressure",
                "runner_unload_failed", "persistent_memory_pressure"} for row in rows):
            print("PILOT STOP: safety stop, incomplete model sequence, or runner failure.")
            return 4
    print(json.dumps({"preflight_requests": len(all_preflight), "pilot_maximum_responses": 60,
                      "pilot_records": sum(1 for _ in pilot_raw.open(encoding="utf-8")),
                      "hashes": hashes}, indent=2))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    raise SystemExit(run())
