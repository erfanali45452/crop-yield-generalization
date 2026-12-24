"""Schema validation, repeated-observation audit and holdout definitions."""
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

KEY = ["Area", "Item", "Year"]
TARGET = "hg/ha_yield"
NUM = ["Year", "average_rain_fall_mm_per_year", "pesticides_tonnes", "avg_temp"]
HELD = {"Argentina", "Brazil", "Mexico"}


def validate(raw):
    required = KEY + NUM[1:] + [TARGET]
    missing = set(required) - set(raw)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = raw[required].copy()
    for col in KEY[:2]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    for col in NUM + [TARGET]:
        df[col] = pd.to_numeric(df[col], errors="raise")
    if df.isna().any().any() or not np.isfinite(df[NUM + [TARGET]]).all().all():
        raise ValueError("Missing or non-finite inputs")
    if not (df.Year.between(1990, 2013) & (df.Year % 1 == 0)).all():
        raise ValueError("Expected integer years from 1990 through 2013")
    if (df[[TARGET, *NUM[1:3]]] < 0).any().any():
        raise ValueError("Yield, rain and pesticide use must be nonnegative")
    return df


def prepare(raw, policy="aggregate"):
    """Apply a declared observational unit policy. Raw rows are for sensitivity only."""
    df = validate(raw)
    if policy == "raw":
        return df
    distinct = df.drop_duplicates()
    if policy == "deduplicate":
        return distinct.reset_index(drop=True)
    if policy != "aggregate":
        raise ValueError(f"Unknown policy: {policy}")
    grouped = distinct.groupby(KEY)
    if (grouped[[TARGET, *NUM[1:3]]].nunique() > 1).any().any():
        raise ValueError("Conflicting yield, rain or pesticide values within a key")
    return grouped.mean().reset_index()


def audit(raw):
    df = validate(raw)
    distinct = df.drop_duplicates()
    sizes = df.groupby(KEY).size()
    return dict(raw_rows=len(df), exact_duplicates=len(df)-len(distinct),
                unique_keys=len(sizes), repeated_keys=int((sizes > 1).sum()),
                maximum_rows_per_key=int(sizes.max()), countries=int(df.Area.nunique()),
                crops=int(df.Item.nunique()), years=sorted(map(int,df.Year.unique())))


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
