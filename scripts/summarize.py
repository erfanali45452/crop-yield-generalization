"""Build publication artifacts from the two recorded run directories."""
from pathlib import Path
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path("results")
TABLES = ROOT / "tables"
FIGURES = ROOT / "figures"
MODELS = ["Crop mean baseline", "Linear Regression", "Random Forest",
          "Gradient Boosting", "XGBoost", "KNN", "Decision Tree", "Bagging Regressor"]
metrics = ["r2", "mae_hg_ha", "rmse_hg_ha", "mape_pct"]
TABLES.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)
agg = pd.read_csv(ROOT / "runs/aggregate/scores.csv")
raw = pd.read_csv(ROOT / "runs/raw/scores.csv")
groups = pd.read_csv(ROOT / "runs/aggregate/subgroups.csv")
fixed = agg[agg.scenario.isin(["S1", "S2", "S3"])]
fixed = fixed[fixed.model.isin(MODELS)]
fixed.to_csv(TABLES / "reproduced_holdouts.csv", index=False)
raw.to_csv(TABLES / "raw_sensitivity.csv", index=False)
folds = agg[agg.scenario.str.startswith("spatial_fold")]
folds.to_csv(TABLES / "spatial_folds.csv", index=False)
folds.groupby("model")[metrics].agg(["mean", "std"]).to_csv(TABLES / "spatial_summary.csv")
agg[agg.model.str.startswith("GB without")].to_csv(TABLES / "ablation.csv", index=False)
groups[groups.scenario.isin(["S1", "S2", "S3"]) & groups.model.isin(MODELS)].to_csv(
    TABLES / "holdout_subgroups.csv", index=False)
for name in ["aggregate", "raw"]:
    shutil.copyfile(ROOT / f"runs/{name}/manifest.json", TABLES / f"{name}_manifest.json")

# Side-by-side heatmap with diverging color anchored at zero.
from matplotlib.colors import TwoSlopeNorm
panels = [fixed.pivot(index="model", columns="scenario", values="r2").loc[MODELS],
          raw.pivot(index="model", columns="scenario", values="r2").loc[MODELS]]
vmin = min(-0.15, min(x.min().min() for x in panels))
norm = TwoSlopeNorm(vmin=vmin, vcenter=0, vmax=1)
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True, layout="constrained")
for ax, data, title in zip(axes, panels, ["One observation per key", "Original row weighting"]):
    im = ax.imshow(data, cmap="RdBu", norm=norm, aspect="auto")
    ax.set_title(title, weight="bold", pad=12)
    ax.set_xticks(range(3), ["S1", "S2", "S3"])
    ax.set_yticks(range(len(MODELS)), MODELS)
    for i in range(len(MODELS)):
        for j in range(3):
            v = data.iloc[i, j]
            ax.text(j, i, f"{v:.3f}", ha="center", va="center",
                    color="white" if sum(im.cmap(norm(v))[:3])/3 < .52 else "#1c2828", fontsize=10)
    for side in ax.spines.values():
        side.set_visible(False)
fig.colorbar(im, ax=axes, label="Test R²", shrink=.8)
fig.suptitle("Crop yield generalization across fixed holdouts", weight="bold", fontsize=16)
fig.savefig(FIGURES / "reproduced_holdouts.png", dpi=180)
plt.close(fig)

# Show fold diversity, not a confidence interval.
fig, ax = plt.subplots(figsize=(9.5, 4.8), layout="constrained")
for i, model in enumerate(MODELS):
    values = folds.loc[folds.model == model, "r2"].to_numpy()
    ax.scatter(values, np.full(len(values), i), color="#187b75", alpha=.75, s=38)
    ax.scatter(values.mean(), i, marker="D", color="#bd632d", s=52, zorder=3)
ax.set_yticks(range(len(MODELS)), MODELS)
ax.invert_yaxis()
ax.axvline(0, color="#708080", lw=.8)
ax.grid(axis="x", alpha=.18)
ax.set_xlabel("Test R² (each dot is a country-group fold; diamond is mean)")
ax.set_title("Spatial transfer across five country-group folds", loc="left", weight="bold")
fig.savefig(FIGURES / "spatial_folds.png", dpi=180)
plt.close(fig)
