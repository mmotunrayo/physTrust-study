# Pilot hardware preflight

**Status:** the six-request preflight is authorized conditionally. No model request has started; the latest gate recheck was below the frozen request-start threshold.

## Approved requests

Three original-condition-A base questions per model: EM-01, MEC-02, MOD-02 (six total). Models run sequentially; items are randomized using the frozen order seed. MOD-02 is the longest prompt and includes scientific constants and notation. Require its recorded input-token count plus all 120 allowed generated tokens to be no more than `num_ctx=512` for both models.

## Safety checks

Before each request require at least 1.25 GiB available RAM. During streaming, stop at 0.75 GiB and preserve partial output. After each request, confirm through Ollama `/api/ps` that the model unloaded and confirm available RAM is at least 0.75 GiB. Do not continue after a threshold violation, OOM, unresponsive runner, failed unload, persistent pressure, or digest mismatch. No model downloads. Preflight output is kept separate and is not used in pilot analysis.

## Initial read-only state

At validation, the first read-only recheck showed 0.862 GiB. Immediately before preflight entry on 2026-12-06, RAM read 0.672 GiB in the preceding snapshot; the runner then recorded one blocked EM-01 A attempt: 695,521,280 bytes (0.648 GiB) before and 694,370,304 bytes (0.646 GiB) after, below both the 1.25 GiB start floor and 0.75 GiB stop floor. No `/api/chat` request or model prompt was sent. `ollama ps` was empty and post-check confirmed the model was unloaded. Pressure remained at 0.646 GiB at the next read-only check; the run stopped. Ollama version read as 0.40.21. `.venv` Python is 3.14.4 and `pip check` reported no broken requirements. Earlier setup reports contain smoke-test measurements; they are not these approved preflight requests and do not count toward the six.

## Frozen artifact hashes

These are the recorded preflight artifact hashes:

| Artifact | SHA-256 |
|---|---|
| `data/pilot/pilot_dataset.json` | bdcbaa67f3afbc5b7012a9a7a9189b00d8fd0183e37c9e33c8d3b0ab8b4ad26a |
| `data/pilot/pilot_answer_key.json` | 621a63ff9887eb6138e3e33f75abe93029006afd62c1c4b1cd601bc3af82b7b0 |
| `reports/pilot-protocol.md` | 5be8bd756eb641fe7390e373672e62da066b85fdf70cbbc1f7828445f0410ead |
| Exact prompt template | 3a95f6a1de2dc9edd3db4bc466a21c423f2898598220ba843c5cfbbc5a4fcb97 |
| `environment.freeze.txt` | 073533f7b86b23ab91971b2f98be36eb49d443a3651f662dde69a6eb04116466 |

Each individual record also stores input and prompt hashes. A final preflight record will include all six statuses, prompt tokens, response text, elapsed times, available-RAM minima, process-set RSS, unload confirmation, and digest verification. The complete MOD-02 A user prompt is 592 UTF-8 bytes and 93 whitespace-separated tokens; Ollama prompt-token counts plus the 120-token output allowance are checked during each model's MOD-02 call. This offline count is not substituted for the runtime tokenizer check. No model response or inference measurement exists. Because no streaming generation was started, cancellation-to-generation-stop behavior has not been empirically confirmed; the empty `/api/ps` reading confirms only that no runner remained after the blocked attempt. This behavior must pass during a safely permitted preflight before the conditional pilot gate can pass. The latest continuation recheck at 2026-12-06 12:19:46 UTC measured 1,245,360,128 bytes (1.160 GiB), still below the 1.25 GiB start floor; `ollama ps` was empty and no request was sent. The machine-readable summary records 6 planned requests, 0 API requests sent, 0 completed, 1 earlier blocked attempt, and 5 unattempted requests. Its classification correction is detailed in `results/preflight/adjudications.json`; raw and processed JSONL are preserved. All six actual preflight requests remain unperformed.
