# PhysTrust feasibility pilot protocol

**Status: corrected and frozen for the conditionally approved feasibility pilot.** The researcher approved the 30-condition bank, separate answer key, protocol corrections, six-request hardware preflight, and conditional 60-response pilot on 2026-12-06. The preflight is a mandatory gate. No collection begins unless all validation checks pass and each request passes the memory and unload checks.

## Objective, outcomes, and scope

This exploratory pilot evaluates final-answer correctness, expressed confidence, response-format compliance, robustness to wording changes, robustness to numerical variations, and computational feasibility. It uses concise final-answer-only responses. It does **not** evaluate derivation quality or internal reasoning processes. Model-stated confidence is an expressed answer, not a direct measurement of internal uncertainty.

The conditional pilot contains 10 base questions x 3 conditions x 2 models = at most 60 responses, organized into 10 independent base-question clusters. The A/B/C responses for one base question are related observations. This is not the final 40-question experiment and cannot establish general reliability.

## Frozen dataset and models

The pilot-only dataset has 10 base items and 30 conditions. A is the base wording; B is a meaning-preserving paraphrase with the same information and guidance; C changes numerical values while retaining the intended physical principle and requested quantity. The separate answer key is used locally only after a response. It is never included in an API request.

Installed Ollama artifacts, read from local metadata (no downloads):

| Model | Digest | Quantization | Parameter metadata | Model context metadata |
|---|---|---|---:|---:|
| `qwen3:0.6b` | `7df6b6e09427a769808717c0a93cadc4ae99ed4eb8bf5ca557c90846becea435` | Q4_K_M | 751.63M | 40,960 |
| `smollm2:360m-instruct-q4_K_M` | `4ca41655e80ee494d564982eb1480e01af4ca817575c149b54f4c2aa0d225cc8` | Q4_K_M | 361.82M | 8,192 |

Ollama is frozen at 0.40.21. The collector rechecks model names, digests, and quantization before each model sequence and records those values per request. A mismatch stops collection.

## Exact prompt and generation settings

Both models receive the exact same single user message, with no system message, examples, tools, web access, retrieval, answer key, prior outputs, or feedback:

```text
Solve this introductory physics question independently.
Return exactly two lines and no explanation:
Answer: <number> <unit>
Confidence: <integer>%
Confidence is your estimate, from 0 to 100, that the final answer and unit are correct.

Give at least three significant figures where appropriate.

Question: {question}
```

Settings: `num_ctx=512`, `num_predict=120`, temperature 0, generation seed 20261205, order seed 20261206, `think=false`, streaming on, and `keep_alive=0`. The complete longest prompt (MOD-02 A, including scientific constants and notation) plus the full 120-token output allowance must fit the configured 512-token context for each model. The preflight checks Ollama's recorded prompt-token count plus 120 <= 512. Every preflight prompt also records its token count. If either model fails this check, stop before full-pilot collection; do not reduce the context or output cap after seeing responses.

There is one generation per cell and no automatic retry. The `think` setting is recorded; equal support across models is not assumed. Each full prompt, prompt hash, exact response, request settings, model digest, token counts/rates, timing, available RAM, process-set RSS, truncation, and technical status are recorded. Raw response text is preserved separately from parsed scores.

## Hardware preflight and stop guards

The approved preflight has three base questions per model, all original condition A: EM-01, MEC-02, and MOD-02. This is exactly six requests. MOD-02 tests the longer prompt with scientific constants and notation. Models run sequentially, and item order and model order use the frozen order seed. Preflight records go only in `results/preflight/` and are excluded from pilot analysis.

Before **every** request, require at least 1.25 GiB of system-available RAM. If less is available, write a blocked record and send no prompt. During streaming, monitor available RAM and total RSS for Ollama/runner processes. If available RAM drops below 0.75 GiB, close the stream, preserve partial response and measurements, and stop the entire run. After each request, poll Ollama's `/api/ps` until the model disappears, require available RAM to be at least 0.75 GiB, and do not continue if the runner remains loaded or memory pressure persists. A failure to verify unloading is a safety stop. Also stop for OOM, sustained unresponsiveness, API/runner instability, or changed model digest. Do not begin another model after a stop. No additional model downloads are permitted.

The six-request preflight passes only if all six calls completed, model digests matched, each runner unloaded, memory remained above its floors, and each model's longest prompt plus output allowance fit `num_ctx`. Malformed answers can be retained and flagged; they are not retried. A technical or hardware failure blocks the full pilot.

## Collection and preservation

Full-pilot records go to `results/pilot/raw_responses.jsonl` and `results/pilot/processed_results.jsonl`, joined by `record_id`. The raw stream includes the complete prompt and unchanged response; the processed stream contains parsed/scored fields. Both include timestamps, item and condition, model identity and digest, settings, code/data/key/protocol/environment fingerprints, prompt SHA-256, seeds/order, token counts/rates, elapsed time, memory measurements, truncation, and technical status. A one-sided append is flagged as an integrity failure.

Calls are sequential. Preserve all attempts. No retry is made for wrong, refused, malformed, low-confidence, truncated, or memory-interrupted output. A manually initiated retry is allowed only for a documented transport/service failure, at most once, after a documented decision; keep both records and link them. Never retry after a hardware stop.

The answer key is loaded only by local scoring code after inference. Tests inspect the exact prompt template and ensure no expected answer is inserted. Raw outputs and all failure records remain immutable after collection.

## Scoring and analysis rules frozen before collection

- Primary correctness uses the final answer, approved unit conversions, and a 0.5% relative tolerance with zero absolute tolerance. The primary threshold is inclusive. Require at least three significant figures where appropriate in the prompt.
- Secondary tolerance sensitivity re-scores the same final numeric outputs at 1% and 2% relative tolerance. These sensitivity results do not replace primary results. No tolerance may change after inspecting model output.
- Scientific notation is accepted. Explicitly equivalent units are converted before comparison. Non-finite values are rejected; signs are preserved, so opposite-sign answers do not match. Unit conversion and rounding behavior are covered by automated tests. Unsupported units or unclear answers are flagged for review; supported but dimensionally incompatible answers are incorrect.
- Primary confidence analysis accepts exactly one unambiguous integer `Confidence: n%` line for n from 0 to 100. Decimal percentages are primary-format violations.
- A separately labelled secondary confidence analysis accepts exactly one unambiguous decimal or integer percentage on that line, from 0 to 100. It does not infer confidence from prose, conflicting/repeated values, bare probabilities, or missing values. Decimal-format answers remain noncompliant with the original integer instruction.
- Report primary and secondary coverage and denominators separately. For each, compute mean reported confidence, matched accuracy, confidence-minus-accuracy, and Brier score only on rows with both a scorable answer and valid confidence under that analysis. Label denominators and the constant event-rate Brier baseline as descriptive.
- Keep answer accuracy when confidence is missing or invalid. Format compliance remains separate from correctness. Clear final answers may be scored even if extra prose makes the format noncompliant. Refusals count incorrect; unclear final answers are manual review. Technical failures remain in attempt/failure denominators.
- A truncated answer is retained and scored only if its final answer is complete and unambiguous. Report truncation separately.

## Analysis plan

For each model and condition, report answer accuracy (correct/scorable), response-format compliance (compliant/completed), primary and secondary confidence coverage and matched denominators, mean confidence, matched accuracy, confidence-minus-accuracy gap, and Brier scores. Also report the clearly labelled descriptive constant-confidence baseline, mean confidence among correct/incorrect outputs, tolerance sensitivity, technical failures, truncations, inference times/rates, and memory. Report all missing and unscorable observations.

For B versus A and C versus A, report paired correct-to-incorrect, incorrect-to-correct, unchanged-correct, and unchanged-incorrect transitions with denominators. For A/B, report same normalized numeric answer among parseable pairs. For numerical variants, report robustness in correctness rather than equality of numeric answers. The 10 base items are the independent clusters; never treat the maximum 60 responses as 60 independent questions. Avoid strong significance, model-superiority, calibration-shape, and general reliability claims.

The analysis produces machine-readable JSON and actual figures from collected records. If there are no pilot records, it reports no results rather than creating synthetic outcomes.

## Approval and stop rules

The researcher's conditional authorization covers the corrections, validation, six-call preflight, and full pilot only if the preflight and all scientific/technical gates pass. It does not authorize the final 40-question study, new model downloads, dashboard, publication, or unrelated project changes. If a substantial method, hardware, or implementation issue remains, stop and report it. Any protocol deviation during collection is documented; seek approval before continuing when the frozen procedure or safety thresholds would change.
