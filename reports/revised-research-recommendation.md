# Revised research recommendation

## Recommendation

Keep PhysTrust as a bounded exploratory project: evaluate answer correctness and explicitly stated model confidence across a base physics question, a meaning-preserving paraphrase, and an isomorphic numerical variant. Keep the proposed 40 base items and treat each base question as the independent cluster. Do not collect participant data or start the final experiment during environment setup.

The Python stack is installed and verified, and Ollama 0.40.21's local API responds. Two low-context smoke tests completed on this 7.66 GB system. Qwen3 returned a correct 6 N answer at 16.54 generated tokens/s and followed the requested confidence format. SmolLM2 returned an incorrect 2 N answer at 18.14 tokens/s and wrote 99.99% confidence, but violated the requested integer/two-line format. Peak sampled Ollama process-set RSS was about 703 MiB and 402 MiB. One item per model cannot establish general physics performance or calibration, and realistic context length has not been profiled.

## Next milestone

1. Run the notebook from an approved Jupyter environment; the current sandbox blocks Jupyter's Windows connection-file ACL operation.
2. Preflight Qwen3 on 5–10 independently reviewed, self-authored physics items at a context length that fits the intended prompts. Record raw answers, accuracy, confidence-format coverage, memory, and speed.
3. Keep a one-model, 40-item exploratory study as the leading scope only if Qwen3's preflight accuracy is not at floor and memory remains stable at the intended context length.
4. Defer a two-model comparison until a second model is shown to answer the domain questions adequately and follow the frozen confidence format. SmolLM2's one wrong answer with a parsed 99.99% confidence and a format violation is a caution to investigate, not enough to estimate its quality or calibration.

The next milestone is a realistic-context preflight, not the 240-response study. Avoid additional model downloads until the existing candidates have passed that check.

## Planning runtime (not a measurement)

The proposed two-model design contains 240 responses (120 per model). If prompt and response lengths stay near the smoke tests (79 input / 16 output tokens for Qwen3; 95 / 20 for SmolLM2), observed processing rates imply about **9 minutes of token work**, plus request overhead and two model loads. The earlier broader planning assumptions (500–1,500 input and 200–600 output tokens per response) imply about **1.2–3.6 hours** of token work. These are scenarios derived from one short prompt per model; the true duration depends on the frozen question/prompt lengths, context size, API overhead, and retries. They are not measured full-study runtimes. A one-model Qwen3 run of 120 answers at smoke-test lengths would take about 4 minutes of token processing, plus overhead.

## Feasibility caveats

- A tiny model can run while still being too weak to answer physics items meaningfully.
- Available RAM is a changing snapshot; repeat it immediately before any inference.
- The model artifact size is not the same as peak RAM use.
- The two smoke-test measurements are documented in `model-feasibility.md`; they are not research findings and do not support model-level accuracy or calibration claims.
