# Local model feasibility report

**Date:** 5 December 2026

## Result

Ollama `0.40.21` is installed and its local API responds. Two models were run sequentially for one short practice question each, at 512-token context, with automatic unload. Final available RAM measured 1.57 GB; C: had 43.27 GB free. These are hardware smoke tests, not research results.

The requested identifier was `qwen3:0.6b`. Ollama lists its Q4_K_M artifact at 523 MB, 752M parameters, and a 40K context window under Apache-2.0. It downloaded as 522 MB locally and completed one short prompt. The second candidate was `smollm2:360m-instruct-q4_K_M`, listed at 271 MB, 362M parameters, and Apache-2.0; it downloaded as 270 MB locally. Model size is not peak runtime memory. [Official Qwen3 listing](https://ollama.com/library/qwen3%3A0.6b), [official SmolLM2 listing](https://ollama.com/library/smollm2%3A360m-instruct-q4_K_M).

## Installation decision

Ollama is installed at version `0.40.21`; `/api/version` and `/api/tags` respond. `ollama ps` is empty after both tests. Qwen3 and SmolLM2 were run sequentially with `num_ctx=512`, `num_predict=120`, temperature 0, thinking disabled, and `keep_alive=0`.

## Benchmark results and limits

| Model | Prompt / generated tokens | Load / API total | Decode speed | Peak Ollama process-set RSS | Minimum free system RAM | Answer / confidence format |
|---|---:|---:|---:|---:|---:|---|
| Qwen3 `qwen3:0.6b` | 79 / 16 | 2.696 / 4.664 s | 16.54 tokens/s | 702.8 MiB | 866 MiB | Correct (6.0 N); compliant (95%) |
| SmolLM2 `smollm2:360m-instruct-q4_K_M` | 95 / 20 | 1.668 / 4.226 s | 18.14 tokens/s | 402.2 MiB | 1,376 MiB | Incorrect (2.0 N); parsed 99.99%, format invalid |

Client wall times were 7.07 s and 6.32 s. Prompt-processing rates were 89.47 and 66.32 tokens/s. Memory was sampled every 100 ms. One short prompt per model is too little to estimate stable throughput or answer quality. SmolLM2 was wrong and reported 99.99% confidence, but its output used a decimal percentage and an extra blank line despite the requested two-line integer format. This warrants broader preflight; it does not estimate its error rate or calibration.

Do not infer or report quality, speed, or calibration from the model's name or parameter count.

Raw smoke-test records: [Qwen3](../results/model_runs/qwen3-0.6b-smoke.json) and [SmolLM2](../results/model_runs/smollm2-360m-smoke.json). Each contains the exact prompt, raw response, runtime options, token/duration fields, and sampled memory observations.

## Official references

- [Ollama Gemma 3 model tags and sizes](https://ollama.com/library/gemma3/tags)
- [Ollama Qwen 0.5B model details](https://ollama.com/library/qwen%3A0.5b)
- [Ollama Qwen3 0.6B model details](https://ollama.com/library/qwen3%3A0.6b)
- [Ollama SmolLM2 360M quantized instruction model](https://ollama.com/library/smollm2%3A360m-instruct-q4_K_M)
- [Ollama Windows download and installation](https://ollama.com/download/windows)
