# Hardware assessment

**Checked:** 5 December 2026. The Windows CIM inventory query was denied, so the prior audit's CPU, OS build, and graphics details below are carried forward rather than independently re-queried.

## Measurements

| Resource | Measurement | Source / confidence |
|---|---:|---|
| Installed RAM | 7.66 GB | Re-read through Windows `GlobalMemoryStatusEx` |
| Available RAM | 0.55 GB and 0.92 GB in prior setup; **1.57 GB** on final recheck after model tests (intermediate post-test reading: 1.69 GB) | Re-read through Windows `GlobalMemoryStatusEx`; current-use snapshot can change |
| Free space on C: | 48.37 GB and 48.34 GB in prior setup; **43.27 GB** on final recheck after model downloads | Re-read through .NET `DriveInfo` |
| Processor | Intel Core i5-6300U @ 2.40 GHz; 2 cores / 4 threads | Prior completed hardware audit; CIM recheck denied |
| Graphics | Intel HD Graphics 520 | Prior completed hardware audit; CIM recheck denied |
| Windows | x64, build 22621 | Prior completed hardware audit; CIM recheck denied |

The current RAM headroom remains limited. The two single-prompt runs succeeded sequentially at 512-token context and each model unloaded afterward. Sampled minimum available system RAM was 866 MiB for Qwen3 and 1,376 MiB for SmolLM2; measured peak Ollama process-set RSS was 703 MiB and 402 MiB, respectively. Final post-test availability was 1.57 GB. Disk remains adequate. These low-context smoke tests do not establish headroom for a full-length research prompt.

## Permission check

A harmless file was created in the workspace, read back, and removed. The check passed. Python can also create and remove files inside the project. Windows CIM queries returned Access denied, so hardware was measured through alternate local APIs where possible.

## Decision

Both models ran at 512-token context and unloaded successfully, but available memory during Qwen3 fell to about 866 MiB. Do not increase context length or begin repeated study calls until a realistic-context memory check is done. The Intel integrated GPU has no dedicated VRAM listed in the previous audit, and GPU versus CPU execution was not captured during these smoke tests.
