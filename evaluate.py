"""Command-line entry point for reproducible crop yield experiments."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import platform

import pandas as pd
from src.crop_yield.data import HELD, KEY, NUM, TARGET, audit, prepare, splits
from src.crop_yield.experiment import evaluate, run
from src.crop_yield.metrics import metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--folds", type=int, default=0)
    parser.add_argument("--policy", choices=["aggregate", "raw", "deduplicate"], default="aggregate")
    parser.add_argument("--ablations", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("results/runs/default"))
    args = parser.parse_args()
    if args.folds == 1 or args.folds < 0:
        parser.error("--folds must be 0 or at least 2")
    raw = pd.read_csv(args.csv)
    clean = prepare(raw, args.policy)
    args.output.mkdir(parents=True, exist_ok=True)
    info = dict(input_sha256=hashlib.sha256(args.csv.read_bytes()).hexdigest(),
                audit=audit(raw), analyzed_rows=len(clean), policy=args.policy,
                folds=args.folds, seed=args.seed, ablations=args.ablations,
                python=platform.python_version(), versions={
                    package: metadata.version(package) for package in
                    ["numpy", "pandas", "scikit-learn", "xgboost"]})
    (args.output / "manifest.json").write_text(json.dumps(info, indent=2) + "\n")
    scores, groups = run(clean, args.folds, args.seed, args.ablations)
    scores.to_csv(args.output / "scores.csv", index=False)
    groups.to_csv(args.output / "subgroups.csv", index=False)
    print(scores[["scenario", "model", "r2", "mae_hg_ha", "mape_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
