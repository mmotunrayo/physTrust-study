"""Sequential pilot collection primitives. This module does not run on import."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import random
import sys
import threading
import time
import uuid

import psutil

from phystrust.ollama_client import MemoryLimitExceeded, OllamaStreamFailure
from phystrust.model_manifest import PILOT_MODEL_MANIFEST
from phystrust.scoring import score_response


PROMPT_TEMPLATE = (
    "Solve this introductory physics question independently.\n"
    "Return exactly two lines and no explanation:\n"
    "Answer: <number> <unit>\n"
    "Confidence: <integer>%\n"
    "Confidence is your estimate, from 0 to 100, that the final answer and unit are correct.\n\n"
    "Give at least three significant figures where appropriate.\n\n"
    "Question: {question}"
)


def make_prompt(question: str) -> str:
    return PROMPT_TEMPLATE.format(question=question)


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def _canonical_hash(value) -> str:
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _file_hash(relative_path: str) -> str | None:
    path = Path(__file__).resolve().parents[2] / relative_path
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _implementation_hash() -> str:
    root = Path(__file__).resolve().parents[2]
    files = ("src/phystrust/collection.py", "src/phystrust/scoring.py", "src/phystrust/units.py",
             "src/phystrust/analysis.py", "src/phystrust/ollama_client.py", "src/phystrust/study_runner.py")
    digest = hashlib.sha256()
    for relative in files:
        digest.update(relative.encode("utf-8"))
        digest.update((root / relative).read_bytes())
    return digest.hexdigest()


def randomized_order(items: list[dict], seed: int) -> list[tuple[dict, str]]:
    """Shuffle item order and balance A/B/C condition position by item index."""
    shuffled = list(items)
    random.Random(seed).shuffle(shuffled)
    order = []
    rotations = (("A", "B", "C"), ("B", "C", "A"), ("C", "A", "B"))
    for index, item in enumerate(shuffled):
        for condition in rotations[index % len(rotations)]:
            order.append((item, condition))
    return order


def randomized_model_order(models: list[dict], seed: int) -> list[dict]:
    ordered = list(models)
    random.Random(seed).shuffle(ordered)
    return ordered


def _ollama_processes() -> list[psutil.Process]:
    found = []
    for proc in psutil.process_iter(["name"]):
        try:
            name = (proc.info.get("name") or "").lower()
            if "ollama" in name or "llama" in name:
                found.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return found


class MemoryMonitor:
    """Sample system available RAM and Ollama process-set RSS during a request."""
    def __init__(self, interval_seconds: float = 0.25, stop_floor_bytes: int = 768 * 1024 * 1024):
        self.interval = interval_seconds
        self.stop_floor_bytes = stop_floor_bytes
        self.minimum_available = psutil.virtual_memory().available
        self.peak_ollama_rss = 0
        self._stop = threading.Event()
        self._low_memory = threading.Event()
        if self.minimum_available < self.stop_floor_bytes:
            self._low_memory.set()
        self._thread: threading.Thread | None = None
        self._capture()

    def _capture(self) -> None:
        self.minimum_available = min(self.minimum_available, psutil.virtual_memory().available)
        if self.minimum_available < self.stop_floor_bytes:
            self._low_memory.set()
        rss = 0
        for proc in _ollama_processes():
            try:
                rss += proc.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        self.peak_ollama_rss = max(self.peak_ollama_rss, rss)

    def _sample(self) -> None:
        while not self._stop.is_set():
            self._capture()
            self._stop.wait(self.interval)

    def __enter__(self):
        self._thread = threading.Thread(target=self._sample, daemon=True)
        self._thread.start()
        return self

    def should_abort(self) -> bool:
        return self._low_memory.is_set()

    def __exit__(self, *_):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2)


def collect_one(client, *, model: dict, item: dict, condition: str,
                answer_key: dict, settings: dict, seed: int,
                order_seed: int | None = None, model_run_order: int | None = None,
                attempt_number: int = 1, retry_of: str | None = None) -> dict:
    """Run exactly one request and retain its raw response or technical failure."""
    question = item["conditions"][condition]["prompt"]
    prompt = make_prompt(question)
    started = time.perf_counter()
    common = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "item_id": item["item_id"], "condition": condition,
        "question_id": item["conditions"][condition]["question_id"],
        "item_definition_sha256": _canonical_hash(item),
        "answer_key_sha256": _canonical_hash(answer_key),
        "protocol_sha256": _file_hash("reports/pilot-protocol.md"),
        "environment_freeze_sha256": _file_hash("environment.freeze.txt"),
        "implementation_sha256": _implementation_hash(),
        "python_version": sys.version.split()[0], "platform": platform.platform(),
        "model_id": model["name"], "model_digest": model.get("digest"),
        "model_quantization": model.get("quantization") or model.get("quantization_level"),
        "ollama_version": model.get("ollama_version"),
        "prompt": prompt, "prompt_sha256": prompt_hash(prompt),
        "seed": seed, "settings": settings,
        "order_seed": order_seed, "model_run_order": model_run_order,
        "attempt_number": attempt_number, "retry_of": retry_of,
    }
    minimum_start = int(settings.get("minimum_start_ram_bytes", 1280 * 1024 * 1024))
    minimum_during = int(settings.get("minimum_during_ram_bytes", 768 * 1024 * 1024))
    available_before = psutil.virtual_memory().available
    if available_before < minimum_start:
        return {**common, "technical_status": "blocked_low_memory_before_request",
                "raw_response": None, "technical_error": "Available system RAM below configured preflight floor",
                "available_ram_before_bytes": available_before,
                "minimum_available_ram_bytes": available_before, "parsed": None, "truncated": False}
    monitor = None
    try:
        api_settings = {key: settings[key] for key in ("num_ctx", "num_predict", "temperature", "think") if key in settings}
        with MemoryMonitor(stop_floor_bytes=minimum_during) as monitor:
            response = client.chat(model=model["name"], prompt=prompt, seed=seed,
                                   abort_if=monitor.should_abort, **api_settings)
        elapsed = time.perf_counter() - started
        message = response.get("message", {}).get("content", "")
        key = answer_key[item["item_id"]]["conditions"][condition]
        scored = score_response(message, key)
        eval_count = response.get("eval_count")
        eval_duration = response.get("eval_duration")
        return {
            **common, "technical_status": "complete", "raw_response": message,
            "parsed": scored, "prompt_tokens": response.get("prompt_eval_count"),
            "generated_tokens": eval_count,
            "prompt_processing_tokens_per_second": _rate(response.get("prompt_eval_count"), response.get("prompt_eval_duration")),
            "generation_tokens_per_second": _rate(eval_count, eval_duration),
            "total_response_seconds": elapsed,
            "available_ram_before_bytes": available_before,
            "minimum_available_ram_bytes": monitor.minimum_available,
            "peak_ollama_rss_bytes": monitor.peak_ollama_rss,
            "truncated": bool(response.get("done_reason") == "length"),
        }
    except MemoryLimitExceeded as exc:
        partial = exc.partial_response
        parsed = score_response(partial, answer_key[item["item_id"]]["conditions"][condition]) if partial else None
        return {**common, "technical_status": "interrupted_memory_pressure", "raw_response": partial,
                "technical_error": str(exc), "total_response_seconds": time.perf_counter() - started,
                "available_ram_before_bytes": available_before,
                "minimum_available_ram_bytes": monitor.minimum_available if monitor else available_before,
                "peak_ollama_rss_bytes": monitor.peak_ollama_rss if monitor else 0,
                "parsed": parsed, "truncated": True}
    except OllamaStreamFailure as exc:
        partial = exc.partial_response
        parsed = score_response(partial, answer_key[item["item_id"]]["conditions"][condition]) if partial else None
        return {**common, "technical_status": "failed", "raw_response": partial or None,
                "technical_error": str(exc), "total_response_seconds": time.perf_counter() - started,
                "available_ram_before_bytes": available_before,
                "minimum_available_ram_bytes": monitor.minimum_available if monitor else available_before,
                "peak_ollama_rss_bytes": monitor.peak_ollama_rss if monitor else 0,
                "parsed": parsed, "truncated": True}
    except Exception as exc:
        return {**common, "technical_status": "failed", "raw_response": None,
                "technical_error": f"{type(exc).__name__}: {exc}",
                "total_response_seconds": time.perf_counter() - started,
                "available_ram_before_bytes": available_before,
                "minimum_available_ram_bytes": monitor.minimum_available if monitor else available_before,
                "peak_ollama_rss_bytes": monitor.peak_ollama_rss if monitor else 0,
                "parsed": None, "truncated": False}


def _rate(count, duration_ns):
    if not isinstance(count, (int, float)) or not isinstance(duration_ns, (int, float)) or duration_ns <= 0:
        return None
    return count / (duration_ns / 1e9)


def append_record(path: str | Path, record: dict) -> None:
    """Append a standalone JSONL record (used for one record stream)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")


def append_record_pair(raw_path: str | Path, processed_path: str | Path, record: dict) -> dict:
    """Persist unchanged response/audit data and parsed scoring as separate files."""
    record_id = record.get("record_id") or uuid.uuid4().hex
    record["record_id"] = record_id
    raw = {key: value for key, value in record.items() if key != "parsed"}
    processed_keys = (
        "record_id", "timestamp_utc", "item_id", "question_id", "condition", "model_id", "model_digest",
        "model_quantization", "ollama_version", "prompt_sha256", "seed", "settings", "attempt_number", "retry_of",
        "order_seed", "model_run_order",
        "item_definition_sha256", "answer_key_sha256", "protocol_sha256", "environment_freeze_sha256",
        "implementation_sha256",
        "python_version", "platform",
        "technical_status", "parsed", "truncated",
        "prompt_tokens", "generated_tokens", "prompt_processing_tokens_per_second",
        "generation_tokens_per_second", "total_response_seconds", "available_ram_before_bytes",
        "minimum_available_ram_bytes", "peak_ollama_rss_bytes", "technical_error", "request_order",
        "available_ram_after_bytes", "runner_unloaded", "post_request_memory_safe", "unload_check_error",
        "unload_check_seconds", "request_cycle_seconds",
    )
    processed = {key: record[key] for key in processed_keys if key in record}
    append_record(raw_path, raw)
    append_record(processed_path, processed)
    return record


def collect_sequence(client, *, model: dict, items: list[dict], condition_codes: tuple[str, ...],
                     answer_key: dict, settings: dict, seed: int,
                     order_seed: int, model_run_order: int,
                     raw_record_path: str | Path, processed_record_path: str | Path) -> list[dict]:
    """Run one model's requests sequentially, appending each outcome immediately.

    A memory block/interruption stops this sequence. Other technical failures stay
    in the record file and the next scheduled cell is attempted without retry.
    """
    _, verified_models = client.verify_model_manifest(PILOT_MODEL_MANIFEST)
    verified_by_name = {entry["name"]: entry for entry in verified_models}
    if model.get("name") not in verified_by_name:
        raise ValueError("Requested model is outside the reviewed local model manifest")
    model = verified_by_name[model["name"]]
    if condition_codes == ("A", "B", "C"):
        cells = randomized_order(items, order_seed)
    else:
        shuffled_items = list(items)
        random.Random(order_seed).shuffle(shuffled_items)
        cells = [(item, code) for item in shuffled_items for code in condition_codes]
    results = []
    for position, (item, condition) in enumerate(cells):
        record = collect_one(client, model=model, item=item, condition=condition,
                             answer_key=answer_key, settings=settings, seed=seed,
                             order_seed=order_seed, model_run_order=model_run_order)
        record["request_order"] = position + 1
        unload_started = time.perf_counter()
        try:
            record["runner_unloaded"] = client.wait_for_model_unload(model["name"])
        except Exception as exc:
            record["runner_unloaded"] = False
            record["unload_check_error"] = f"{type(exc).__name__}: {exc}"
        record["unload_check_seconds"] = time.perf_counter() - unload_started
        record["request_cycle_seconds"] = (record.get("total_response_seconds") or 0.0) + record["unload_check_seconds"]
        record["available_ram_after_bytes"] = psutil.virtual_memory().available
        record["post_request_memory_safe"] = record["available_ram_after_bytes"] >= int(
            settings.get("minimum_during_ram_bytes", 768 * 1024 * 1024))
        if record.get("technical_status") == "blocked_low_memory_before_request":
            # Keep the causal status: no API request was sent; the current low-RAM
            # state also requires stopping the run at the post-check.
            if not record["post_request_memory_safe"]:
                record["technical_error"] = "Blocked before request; available RAM was also below the stop floor"
        elif not record["runner_unloaded"]:
            record["technical_status"] = "runner_unload_failed"
            record["technical_error"] = "Ollama still reports the model loaded after the request"
        elif not record["post_request_memory_safe"]:
            record["technical_status"] = "persistent_memory_pressure"
            record["technical_error"] = "Available RAM remained below the configured stop floor after request"
        append_record_pair(raw_record_path, processed_record_path, record)
        results.append(record)
        if record["technical_status"] in {"blocked_low_memory_before_request", "interrupted_memory_pressure",
                                          "runner_unload_failed", "persistent_memory_pressure"}:
            break
    return results

