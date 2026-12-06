# Implementation audit

**Audit date:** 2026-12-06  
**Scope:** pilot dataset and key, exact prompt, scoring, confidence parsing, collection controls, model manifests, dependency environment, raw-record handling, and analysis outputs. This audit is run before the approved hardware preflight. No preflight response is a pilot result.

## Corrections made

1. Audited all 30 conditions and corrected the listed A/B mismatches. The complete exact before/after wording log and all ten item reviews are in `pilot-dataset-validation.md`.
2. Froze the concise final-answer-only prompt and added `Give at least three significant figures where appropriate.` This pilot measures final-answer correctness, expressed confidence, response-format compliance, wording robustness, numerical-variation robustness, and computational feasibility. It does not assess derivation quality or internal reasoning.
3. Kept 0.5% relative tolerance as primary and added 1% and 2% sensitivity-only outcomes. Tolerance does not depend on model outputs.
4. Separated integer-only primary confidence from decimal-percentage secondary confidence. Decimal percentages remain format violations. Conflicting, unclear, missing, or prose-only confidence is not inferred.
5. Expanded the hardware preflight from four to six requests: A for EM-01, MEC-02, MOD-02 for each model.
6. Added after-request `/api/ps` polling and post-request RAM checks. Collection stops if the model remains loaded or available RAM remains below 0.75 GiB. Each call checks RAM before request and monitors during streaming.

## Validation checklist and evidence

| Check | Status / method |
|---|---|
| Reference answers | All 30 values recomputed from equations and constants in automated tests; key values retained. |
| Transformations | All 10 A/B/C triplets checked; explicit wording log is in validation report. |
| Automated suite | **Pass:** 27 tests passed, including 30-value formula recalculation, transformations, tolerance/sign/unit/scientific-notation cases, dual confidence analysis, memory pre-request blocking, and unload polling. |
| Dependency consistency | `.venv` Python 3.14.4; `pip check` reported no broken requirements after the final code changes. |
| Model artifacts | Ollama 0.40.21; digests and quantization rechecked from local metadata before each model sequence. No downloads. |
| Exact prompt | One constant template in `collection.py`; prompt SHA-256 recorded per request. Template hash recorded in validation manifest. |
| Context fit | `num_ctx=512`, `num_predict=120`; for MOD-02 A, verify recorded prompt-token count + 120 <= 512 for each model before pilot. |
| Scoring | Tests cover scientific notation, supported equivalent units, sign handling, inclusive primary tolerance, sensitivity thresholds, and precision/rounding. |
| Confidence | Integer primary and decimal secondary analyses have distinct fields and matched denominators; decimal remains format-noncompliant. |
| Memory monitoring | Pre-request 1.25 GiB gate, streaming 0.75 GiB stop floor, post-call RAM check, and Ollama `/api/ps` unload confirmation. The preflight stopped before inference, so live stream cancellation and unload after an interrupted generation remain unverified; this blocks progression to the full pilot. |
| Raw response preservation | Raw and processed JSONL records are separately appended and linked; raw retains the exact prompt/response; partial streams remain recorded. |
| Answer-key isolation | Runner builds prompts exclusively from the answer-free dataset. Automated checks reject answer-key values embedded in prompts. |
| Notebook/security | Run analysis through the approved `.venv` Python interpreter. Do not alter Windows ACL or bypass Jupyter security if its known kernel issue persists. |

## Frozen artifacts

Exact SHA-256 values for dataset, answer key, protocol, prompt template, and environment freeze are recorded below and in `pilot-hardware-preflight.md` before any request. The collection records additionally retain per-prompt and code/data/key/protocol/environment hashes. Full output environment hash is updated only before collection; do not modify frozen files during a run.

| Frozen artifact | SHA-256 |
|---|---|
| Dataset | `bdcbaa67f3afbc5b7012a9a7a9189b00d8fd0183e37c9e33c8d3b0ab8b4ad26a` |
| Answer key | `621a63ff9887eb6138e3e33f75abe93029006afd62c1c4b1cd601bc3af82b7b0` |
| Protocol | `5be8bd756eb641fe7390e373672e62da066b85fdf70cbbc1f7828445f0410ead` |
| Prompt template | `3a95f6a1de2dc9edd3db4bc466a21c423f2898598220ba843c5cfbbc5a4fcb97` |
| Environment freeze | `073533f7b86b23ab91971b2f98be36eb49d443a3651f662dde69a6eb04116466` |
| Implementation modules | `50524169e49b53adf001ac95927560ff2fee9f3565150272a92a28f2d428983f` |

## Known limits

The installed runtime/model pair is local and small; one sample per cell does not estimate generation variability. Available RAM is variable. A Windows Jupyter kernel ACL error was previously observed; analysis may be run through the project interpreter without changing security settings. The pilot contains ten item clusters and supports descriptive feasibility reporting only.

## Current collection gate

At preflight entry, the preceding RAM snapshot was 0.672 GiB; the runner measured 695,521,280 bytes (0.648 GiB) before the blocked attempt and 694,370,304 bytes (0.646 GiB) after, below both floors. One EM-01 A attempt was recorded as blocked; zero `/api/chat` requests were sent. Ollama `/api/ps` was empty. The first prior-session follow-up read measured 0.646 GiB. On continuation, a check during validation measured 0.887 GiB and a fresh post-test recheck measured 1.160 GiB, still below the 1.25 GiB start floor. No further inference request was sent. The original raw JSONL is unchanged; `results/preflight/adjudications.json` corrects a derived status overwritten by the earlier post-check code. Stream cancellation during live inference remains unverified, so the conditional pilot gate did not pass.
