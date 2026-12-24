# Reproduction guide

Run from the repository root using Python 3.12. Create and activate a virtual environment, then install the pinned direct dependencies.

```sh
python -m venv .venv
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Activate before installation (PowerShell: `.venv\Scripts\Activate.ps1`; Linux/macOS: `source .venv/bin/activate`). Obtain the data using the [data guide](../data/README.md). The experiments never download input data automatically.

```sh
python evaluate.py data/yield_df.csv --folds 5 --ablations --output results/runs/aggregate
python evaluate.py data/yield_df.csv --policy raw --output results/runs/raw
python scripts/summarize.py
```

Each run writes scores, subgroup diagnostics and a run manifest identifying the exact input SHA-256, analysis policy, random seed, and dependency versions. Generated raw data and run directories are intentionally ignored. The summarization script creates the published aggregate tables and figure; it does not retrain models. Exact floating-point results can depend on hardware and dependency versions.

The legacy notebook is preserved byte-for-byte for historical traceability. The revised command-line analysis is the canonical runnable workflow.
