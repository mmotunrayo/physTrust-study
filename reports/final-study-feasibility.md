# Final-study feasibility criteria and recommendation

**Status:** criteria applied to the conditional pilot. No pilot results are available yet, and the latest available-RAM check was 1.160 GiB, below the preflight start floor; model-specific feasibility is therefore not yet measured. These predeclared criteria are applied equally to both models.

## Decision criteria

1. **Hardware gate:** all six approved preflight calls (A for EM-01, MEC-02, MOD-02 for each model) complete sequentially; available RAM begins each request at or above 1.25 GiB and never falls below 0.75 GiB; every runner unloads; no out-of-memory event or observed system instability. MOD-02 full prompt plus the 120-token output allowance must fit `num_ctx=512`. Any failure means no full pilot.
2. **Operational completeness:** at least 29 of 30 scheduled pilot cells per model produce technically complete responses after at most one logged manual retry for a transport/service failure. Wrong, malformed, refused, low-confidence, or truncated responses are not retried.
3. **Scorable outcomes:** manual-review/unscorable answers at most 5% of completed responses after adjudication. Above that, fix and separately validate the parser/key before any final study.
4. **Primary confidence coverage:** at least 24/30 (80%) of cells per model have an integer-format primary confidence and scorable answer. Decimal-only secondary coverage does not satisfy this original-format criterion.
5. **Outcome variation:** at least five correct and five incorrect outcomes among 30 per model to describe confidence-versus-correctness; otherwise report floor/ceiling behavior and do not claim discrimination feasibility.
6. **Confidence variation:** at least three distinct reported values spanning 10 percentage points as a pragmatic minimum for describing elicited-confidence variation. Constant confidence may still yield a Brier score but does not support shape/discrimination claims.
7. **Runtime:** project the final 240 calls from the six-call preflight, including sequential unload/load overhead. Target <=2 hours for 60 pilot calls and <=8 hours for the planned 240-call final design. If estimates exceed these limits or vary substantially between equivalent preflight items, reduce scope or revise before approval.
8. **Reproducibility:** before any final study, independently review and freeze a distinct 40-item dataset and key, exact prompt, model digests, versions, settings, randomization, dependencies, analysis code, and scoring tests. The pilot questions must not be reused as final items.

These are workflow screens, not statistical standards. Results from 10 clusters remain descriptive and cannot establish model reliability or superiority.

## Model and scope recommendation

Apply the same criteria to Qwen3 and SmolLM2. Retain both only if each independently meets the operational, primary-confidence, and outcome-variation criteria. If one model meets them and the other does not, use one only after reframing as a focused case study and revising the protocol. If both fail on confidence/outcome variation, revise the research question toward final-answer accuracy, format and wording/numerical robustness. If hardware/runtime fails, reduce scope or defer collection. Consider another model only after separate approval and a separate hardware check. Never select a model because its findings are favorable.

**Current recommendation before the approved preflight:** D, reduce or defer the experimental scope until the 1.25 GiB request-start gate can be met consistently. A practical route is to free memory from nonessential applications and recheck, or use an available higher-memory computer with the same frozen models and environment after separate setup validation; keep the thresholds unchanged. This is a hardware-readiness recommendation, not a model comparison. Neither model can yet be retained or selected on pilot evidence. Reassess after the preflight and conditional pilot if those gates pass.

## Runtime estimate status

The six-call preflight has not run, so cold-load/reload time at the frozen full prompt has not been measured. Earlier single-prompt smoke checks report client wall times of 7.07 s (Qwen3) and 6.32 s (SmolLM2). A purely illustrative projection at those old one-prompt times is about 6.7 minutes for 60 calls and 26.8 minutes for 240 calls, before study ordering, logging, review, pauses, and variability. These smoke prompts are shorter and do not establish an end-to-end runtime. Replace this projection with the six-request measured estimate only if preflight passes.
