"""Evaluate country-level crop yield estimates using explicit holdouts."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import BaggingRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

KEY = ["Area", "Item", "Year"]
TARGET = "hg/ha_yield"
NUM = ["Year", "average_rain_fall_mm_per_year", "pesticides_tonnes", "avg_temp"]
HELD = {"Argentina", "Brazil", "Mexico"}


def prepare(raw):
    """Give each country, crop and year one observation."""
    df = raw[KEY + NUM[1:] + [TARGET]].copy()
    for col in KEY[:2]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    for col in NUM + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="raise")
    if df.isna().any().any() or not np.isfinite(df[NUM + [TARGET]]).all().all():
        raise ValueError("Missing or non-finite inputs")
    if not (df.Year.between(1990, 2013) & (df.Year % 1 == 0)).all():
        raise ValueError("Expected integer years from 1990 through 2013")
    grouped = df.drop_duplicates().groupby(KEY)
    if (grouped[[TARGET, *NUM[1:3]]].nunique() > 1).any().any():
        raise ValueError("Conflicting yield, rain or pesticide values within a key")
    return grouped.mean().reset_index()


def splits(df, folds=0):
    early = df.Year <= 2004
    held = df.Area.isin(HELD)
    if set(df.loc[held & ~early, "Area"]) != HELD:
        raise ValueError("Missing a test country after 2004")
    yield "S1", df[early & ~held], df[~early & held]
    yield "S2", df[early], df[~early & df.Area.isin(df.loc[early, "Area"])]
    yield "S3", df[~held], df[held]
    if folds:
        for i, (train, test) in enumerate(GroupKFold(folds).split(df, groups=df.Area)):
            yield f"spatial_fold_{i+1}", df.iloc[train], df.iloc[test]


def models():
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(random_state=42),
        "Gradient Boosting": GradientBoostingRegressor(random_state=42),
        "XGBoost": XGBRegressor(random_state=42, n_jobs=2),
        "KNN": KNeighborsRegressor(n_neighbors=5),
        "Decision Tree": DecisionTreeRegressor(random_state=42),
        "Bagging Regressor": BaggingRegressor(n_estimators=150, random_state=42),
    }


def metrics(actual, predicted):
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    mask = y != 0
    mse = mean_squared_error(y, p)
    return dict(r2=r2_score(y, p) if len(y) > 1 and np.ptp(y) else np.nan,
                mae_hg_ha=mean_absolute_error(y, p), mse=mse, rmse_hg_ha=np.sqrt(mse),
                mape_pct=100 * np.abs((y[mask] - p[mask]) / y[mask]).mean()
                if mask.any() else np.nan, mape_n=int(mask.sum()))


def evaluate(df, folds=0):
    for name, train, test in splits(df, folds):
        if len(train) < 5 or test.empty:
            raise ValueError(f"Insufficient data for {name}")
        for label, model in models().items():
            numeric = StandardScaler() if label == "KNN" else "passthrough"
            features = ColumnTransformer([
                ("numeric", numeric, NUM),
                ("crop", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["Item"]),
            ])
            pipe = make_pipeline(features, model)
            cols = NUM + ["Item"]
            pipe.fit(train[cols], train[TARGET])
            pred = pipe.predict(test[cols])
            yield dict(scenario=name, model=label, train_n=len(train), test_n=len(test),
                       test_areas="|".join(sorted(test.Area.unique())),
                       **metrics(test[TARGET], pred))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--folds", type=int, default=0, help="Extra spatial folds")
    args = parser.parse_args()
    raw = pd.read_csv(args.csv)
    clean = prepare(raw)
    print(f"{len(raw)} input rows -> {len(clean)} country-crop-years")
    scores = pd.DataFrame(evaluate(clean, args.folds))
    output = Path("results/runs/scores.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    scores.to_csv(output, index=False)
    print(scores[["scenario", "model", "r2", "mae_hg_ha", "mape_pct"]].to_string(index=False))
