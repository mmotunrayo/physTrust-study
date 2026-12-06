# Environment setup report

**Date:** 5 December 2026

## Completed

- Confirmed workspace create/read/delete access using a harmless temporary file.
- Read both supplied planning documents: `phystrust-scientific-research-and-implementation-plan.md` and `rc-trust-2027-deep-research-and-portfolio-strategy.md`.
- Initialized a local Git repository on `master`. No commit or remote was created. A later attempt to rename the branch failed because the sandbox denied writes to `.git`; the repository remains initialized and readable.
- Created the repository layout for data, source code, tests, notebooks, results, and reports.
- Created `.venv` with Python 3.14.4; pip is now 26.3.0 after the user's manual setup.
- Verified all eight `requirements.txt` version floors. Imports succeeded: NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, Matplotlib 3.11.2, scikit-learn 1.9.1, statsmodels 0.15.0, JupyterLab 4.6.7, and ipykernel 7.4.0. `pip check` reported no broken requirements.
- Verified Ollama 0.40.21 is installed and its local API responds. Downloaded `qwen3:0.6b` (522 MB locally) and `smollm2:360m-instruct-q4_K_M` (270 MB locally); both unloaded after their single smoke tests.
- Added a beginner learning notebook and standard-library research utilities.

## Dependency verification

The previous package installation attempt failed because the package index was unavailable. The user subsequently completed setup manually. The installed versions now meet the release floors in `requirements.txt`; the file contains minimum versions rather than a frozen lock.

## Other checks

- Python: `3.14.4`.
- pip in `.venv`: `26.3.0`.
- Git: `2.54.0.windows.1`.
- Winget: command returned exit code 1 without usable version or package listing output; package-manager availability is unverified.
- Scientific packages: all eight requirement entries installed and imports verified as listed above.
- Automated tests: all five existing `unittest` tests pass.
- Notebook: all three code cells execute directly in Python and the notebook file remains unchanged. A full Jupyter kernel run was blocked when Jupyter's Windows connection-file ACL step returned `WinError 5`. That security step was not disabled or bypassed.
- Ollama: version `0.40.21`; local API is reachable. Both models appear in `ollama list`; `ollama ps` is empty after the tests.
- Hardware smoke tests: one short, low-context prompt per model; raw outputs and measurements are saved in `results/model_runs/`. These are pilot checks, not study findings.

## Note on temporary files

Python's `ensurepip` could not write its staged wheel in its normal temporary location under the sandbox restrictions. Pip was bootstrapped using the bundled wheel copied into the workspace. Pip warned that it could not clean several temporary staging directories in the user temp area. The failed bootstrap left a protected staging directory under the ignored project `.tmp/` folder. The Jupyter execution attempt also left a protected temporary directory under ignored `results/tmp/`; both remain because the sandbox denied access, and neither was forcibly removed.
