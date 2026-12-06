# Research limitations and safeguards

## Scope and outcomes

The 10 project-authored pilot items are not representative of introductory physics and are pilot-only. The study evaluates final-answer correctness, expressed confidence, response-format compliance, robustness to wording changes, robustness to numerical variations, and computational feasibility. It does not evaluate derivation quality or internal reasoning. Confidence is a stated percentage, not a direct reading of internal uncertainty.

## Scoring

Primary numerical tolerance is 0.5% relative; 1% and 2% are sensitivity-only. Primary confidence requires an integer percentage on the requested line. A separate decimal-allowed analysis does not change compliance status. Missing confidence is excluded from confidence metrics but not answer accuracy. Equivalent-unit handling is limited to the explicit unit table; other legitimate forms may need review. Final answers determine correctness, not explanations.

## Models, hardware and reproducibility

Qwen3 0.6B and SmolLM2 360M are small quantized local models; findings do not generalize to hosted, larger, newer, or other models. Differences are confounded by size, training, tokenization and instruction tuning. One response per cell does not measure generation variability. RAM readings change with other system activity; a prior smoke test is not a safety guarantee. The runner enforces 1.25 GiB start and 0.75 GiB stop floors and verifies unloading after each request. Process-set RSS is a sampled approximation, not total memory use.

## Statistical interpretation

The 10 base questions are the independent clusters. A/B/C outputs are paired; 60 possible outputs are not 60 independent questions. Brier scores can be unstable for this small, selected set. The constant event-rate baseline is estimated on the same observations and is descriptive only. Avoid strong significance, model-superiority, internal-calibration, general reliability, causal wording-effect, or student-learning claims.

## Current collection status

On 2026-12-06, An earlier RAM snapshot read 0.672 GiB; the blocked preflight check measured 0.648 GiB before and 0.646 GiB after. Both are below the 1.25 GiB start and 0.75 GiB stop floors. One blocked attempt is preserved; no `/api/chat` request or model response occurred. The continuation recheck measured 1.160 GiB, below the start floor, so no further request was sent. The six-request preflight and pilot remain incomplete. If the known Jupyter kernel ACL issue persists, run the notebook code using the approved project Python interpreter without changing ACL/security settings.
