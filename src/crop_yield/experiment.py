"""Fixed holdout scoring with subgroup diagnostics and optional ablations."""
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from .data import NUM, TARGET, splits
from .models import models, predict, crop_mean
from .metrics import metrics


def predictions(df, folds=0, seed=42, baseline=False, ablations=False):
    for name, train, test in splits(df, folds):
        if len(train) < 5 or test.empty:
            raise ValueError(f"Insufficient data for {name}")
        if baseline:
            yield name, "Crop mean baseline", train, test, crop_mean(train, test)
        for label, model in models(seed).items():
            yield name, label, train, test, predict(label, model, train, test)
        if ablations and name in {"S1", "S2", "S3"}:
            for removed in NUM:
                numeric = [x for x in NUM if x != removed]
                yield name, f"GB without {removed}", train, test, predict(
                    "Gradient Boosting", GradientBoostingRegressor(random_state=seed),
                    train, test, numeric)


def score(name, label, train, test, pred):
    return dict(scenario=name, model=label, train_n=len(train), test_n=len(test),
                test_areas="|".join(sorted(test.Area.unique())), **metrics(test[TARGET], pred))


def evaluate(df, folds=0):
    for args in predictions(df, folds):
        yield score(*args)


def run(df, folds=0, seed=42, ablations=False):
    rows, groups = [], []
    for name, label, train, test, pred in predictions(df, folds, seed, True, ablations):
        rows.append(score(name, label, train, test, pred))
        panel = test[["Area", "Item", TARGET]].assign(prediction=pred)
        for key in ["Area", "Item"]:
            for value, part in panel.groupby(key):
                groups.append(dict(scenario=name, model=label, group_type=key, group=value,
                                   n=len(part), **metrics(part[TARGET], part.prediction)))
        print(f"{name}: {label}", flush=True)
    return pd.DataFrame(rows), pd.DataFrame(groups)
