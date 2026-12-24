"""Metrics on original yield units with an explicit zero-target policy."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def metrics(actual, predicted):
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    mask = y != 0
    mse = mean_squared_error(y, p)
    return dict(r2=r2_score(y, p) if len(y) > 1 and np.ptp(y) else np.nan,
                mae_hg_ha=mean_absolute_error(y, p), mse=mse, rmse_hg_ha=np.sqrt(mse),
                mape_pct=100 * np.abs((y[mask] - p[mask]) / y[mask]).mean()
                if mask.any() else np.nan, mape_n=int(mask.sum()))
