# Experiment artifacts

## Revised real-data runs

| Artifact | Contents |
| --- | --- |
| [reproduced_holdouts.csv](tables/reproduced_holdouts.csv) | Eight models, three fixed scenarios, aggregate policy |
| [raw_sensitivity.csv](tables/raw_sensitivity.csv) | Same models and fixed scenarios, source row weighting |
| [spatial_folds.csv](tables/spatial_folds.csv) | Eight models across five grouped-country folds |
| [spatial_summary.csv](tables/spatial_summary.csv) | Descriptive mean and SD by model |
| [ablation.csv](tables/ablation.csv) | Gradient Boosting with each numeric input removed individually |
| [holdout_subgroups.csv](tables/holdout_subgroups.csv) | Country-wise and crop-wise errors and support for the fixed holdouts |
| [aggregate_manifest.json](tables/aggregate_manifest.json) | Dataset checksum, parameters and environment |
| [raw_manifest.json](tables/raw_manifest.json) | Raw sensitivity run provenance |

All 100 model/scenario/ablation scores were computed from the independently retrieved public copy documented in the [data guide](../data/README.md). Do not treat fold standard deviations as confidence intervals. MAPE is percent; yield errors use hg/ha. Small constant-target subgroups have undefined R² (blank field).

The Gradient Boosting ablation without pesticides produces substantially lower S1 and S3 R² in the aggregate run, while dropping rainfall improves both. These are descriptive comparisons, subject to multiple testing and holdout reuse. Do not select a final feature subset based on the reported holdout values.

## Historical archive

[historical.csv](tables/historical.csv) transcribes cell 130 of the original notebook, with S1 MAPE converted to percent. The original [comparison](figures/holdouts.svg), [predictions](figures/predictions.png) and [residual plot](figures/residuals.png) show historical, not revised, results.

## Figure reproduction

Run both experiments as documented in [reproduce.md](../docs/reproduce.md), then execute `python scripts/summarize.py` from the repository root.
