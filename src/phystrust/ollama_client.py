"""Small sequential client for Ollama's loopback HTTP API."""

from __future__ import annotations

import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class OllamaClient:
    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: float = 900):
        parsed = urlparse(base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("Pilot client is restricted to Ollama on this computer")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, path: str, payload: dict | None = None) -> dict:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {} if data is None else {"Content-Type": "application/json"}
        request = Request(self.base_url + path, data=data, headers=headers)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Ollama request failed at {path}: {exc}") from exc

    def version(self) -> dict:
        return self._request("/api/version")

    def tags(self) -> dict:
        return self._request("/api/tags")

    def running_models(self) -> list[dict]:
        return self._request("/api/ps").get("models", [])

    def wait_for_model_unload(self, model: str, *, timeout: float = 30.0,
                              poll_interval: float = 0.5) -> bool:
        """Confirm the runner has released a model before collection continues."""
        deadline = time.monotonic() + timeout
        while True:
            loaded = any(row.get("name") == model for row in self.running_models())
            if not loaded:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(poll_interval)

    def verify_model_manifest(self, expected_models: list[dict]) -> tuple[dict, list[dict]]:
        """Read local runtime/model metadata and stop on a name, digest, or quantization change."""
        runtime = self.version()
        installed = self.tags().get("models", [])
        by_name = {model.get("name"): model for model in installed}
        verified = []
        for expected in expected_models:
            actual = by_name.get(expected["name"])
            if actual is None:
                raise RuntimeError(f"Required local model is not installed: {expected['name']}")
            details = actual.get("details", {})
            if actual.get("digest") != expected["digest"]:
                raise RuntimeError(f"Model digest changed for {expected['name']}; stop and review the protocol")
            if details.get("quantization_level") != expected["quantization"]:
                raise RuntimeError(f"Model quantization changed for {expected['name']}; stop and review the protocol")
            verified.append({**expected, "ollama_version": runtime.get("version"), "digest_verified": True})
        return runtime, verified

    def chat(self, *, model: str, prompt: str, seed: int, num_ctx: int = 512,
             num_predict: int = 120, temperature: float = 0.0, think: bool = False,
             abort_if=None) -> dict:
        """Make one sequential streaming request; closing it cancels on memory pressure."""
        body = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
            "think": think,
            "keep_alive": 0,
            "options": {"num_ctx": num_ctx, "num_predict": num_predict,
                        "temperature": temperature, "seed": seed},
        }
        data = json.dumps(body).encode("utf-8")
        request = Request(self.base_url + "/api/chat", data=data,
                          headers={"Content-Type": "application/json"})
        chunks = []
        final = {}
        try:
            with urlopen(request, timeout=self.timeout) as response:
                for line in response:
                    if abort_if is not None and abort_if():
                        raise MemoryLimitExceeded("Available RAM crossed the configured stop floor", "".join(chunks))
                    if not line.strip():
                        continue
                    chunk = json.loads(line.decode("utf-8"))
                    message = chunk.get("message", {})
                    chunks.append(message.get("content", ""))
                    final.update(chunk)
            if abort_if is not None and abort_if():
                raise MemoryLimitExceeded("Available RAM crossed the configured stop floor", "".join(chunks))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise OllamaStreamFailure(f"Ollama request failed at /api/chat: {exc}", "".join(chunks)) from exc
        if final.get("done") is not True:
            raise OllamaStreamFailure("Ollama stream ended without a completion marker", "".join(chunks))
        final["message"] = {"content": "".join(chunks)}
        return final


class MemoryLimitExceeded(RuntimeError):
    def __init__(self, message: str, partial_response: str = ""):
        super().__init__(message)
        self.partial_response = partial_response


class OllamaStreamFailure(RuntimeError):
    def __init__(self, message: str, partial_response: str = ""):
        super().__init__(message)
        self.partial_response = partial_response

