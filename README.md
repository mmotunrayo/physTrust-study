
# PhysTrust Study Workspace

This repository is the setup workspace for a small, exploratory study of answer accuracy and model-stated confidence on controlled introductory-physics question variants. It is not the final experiment. It contains 10 reviewed pilot-only questions and a separate answer key; scientific wording corrections are logged. The six-request preflight is conditional on the hardware gate. No pilot responses were collected; one preflight attempt was blocked before inference.

## Current status

- Local Git repository initialized; no commits or remote have been created.
- Python 3.14.4 virtual environment and all `requirements.txt` dependencies are installed and verified.
- The expanded standard-library test suite passes: 27 tests. Pilot notebook code cells run directly; Jupyter kernel startup is blocked by a Windows ACL error when securing its connection file.
- Ollama 0.40.21 is installed and its local API responds. Qwen3 0.6B and SmolLM2 360M were each run once with a short context; see the feasibility report for measurements and limits.
- A six-request preflight is conditionally approved (EM-01, MEC-02, MOD-02 A for each model). Preflight entry measured 0.648 GiB (0.646 GiB after the check), below the start and stop thresholds. One attempt was recorded as blocked, zero requests were sent, and the run stopped. Do not resume until memory pressure clears; recheck before each request.
- `environment.freeze.txt` records the installed Python package versions without replacing `requirements.txt`.
- Research planning source documents are preserved at the repository root.

See `reports/` for setup measurements, the implementation audit, frozen protocol, validation notes, and the blocked preflight/final-study decision.

## Layout

- `data/pilot/`: corrected pilot-only question prompts and separate answer key.
- `notebooks/`: beginner Python learning notebook and pilot analysis notebook.
- `src/phystrust/`: small, auditable research utilities.
- `tests/`: standard-library automated tests.
- `results/`: contains the two earlier one-prompt smoke-test records; pilot response files are ignored by Git.
- `reports/`: environment and feasibility documentation.

## Run the tests

From PowerShell in this directory:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The scoring utilities use only the Python standard library. Scientific packages are listed in `requirements.txt` and are available in `.venv`.
