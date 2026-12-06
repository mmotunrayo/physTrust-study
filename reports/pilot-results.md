# Pilot results

**Status: no pilot responses collected as of the latest implementation review.** The conditional pilot has a mandatory six-request preflight. The preceding snapshot read 0.672 GiB; at preflight entry the runner measured 0.648 GiB before and 0.646 GiB after its blocked check, below both safety floors. The runner logged one blocked EM-01 A attempt, sent zero `/api/chat` requests, confirmed no model remained loaded, and stopped. The latest continuation check measured 1.160 GiB, still below the 1.25 GiB request-start floor; no request was sent. This report contains no model accuracy, confidence, Brier, transition, inference, or pilot runtime result.

The blocked preflight record is in `results/preflight/` and excluded here. The six actual preflight requests have not run. Pilot results will be computed only from `results/pilot/raw_responses.jsonl` and `results/pilot/processed_results.jsonl`, preserving failed attempts and unmatched storage records.

The analysis will report answer accuracy and response-format compliance by model/condition; integer-primary and decimal-secondary confidence coverage, denominators, means, matched accuracy, confidence gaps and Brier scores; the descriptive constant event-rate Brier baseline; paired correctness transitions; A/B answer consistency; C numerical robustness; 0.5%, 1%, and 2% tolerance analyses; failures, truncations, latency, token rates, memory, and projected final-study runtime. All missing denominators will be visible. Ten base questions, not 60 responses, are the independent clusters.

No outcome table or figure is generated from invented or practice values. The notebook and machine-readable analysis outputs are generated after real pilot records exist.
