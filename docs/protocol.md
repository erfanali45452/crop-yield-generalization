# Evaluation protocol

Predict annual national crop yield (hg/ha) given the crop type, year, annual rainfall, pesticide total and mean temperature. The observed annual covariates may be unavailable before harvest; this is a conditional estimation study. Country identifiers are used only for grouping, not prediction.

## Research questions

- RQ1: How does performance vary across three fixed temporal and geographical holdouts?
- RQ2: How sensitive are scores to repeated observations of national crop yield?
- RQ3: How much do errors vary over countries and crops, including countries absent from model training?
- RQ4: How does dropping one input at a time affect Gradient Boosting performance?

## Observation policy

The primary analysis uses one country–crop–year key. Identical rows are removed on the seven scientific fields. Remaining temperature values are averaged within the key. Conflicting yield, rainfall or pesticide totals within the same key trigger an error. This unweighted mean assumes distinct temperatures have equal relevance; original station-level geography and sampling weights are unknown. The raw-row analysis retains the source's weighting for sensitivity.

## Models and evaluation

Use seven fixed regressors with the documented code defaults and seed 42. The training crop mean serves as a simple baseline and falls back to the global training mean for unseen crops. Train a fresh preprocessing pipeline and model inside each split. Scale numeric inputs for the distance-based KNN model; encode crop identity using training categories. Unknown crops receive a zero vector for identity. Do not tune on a fixed holdout.

- S1: Other countries (1990–2004) → Argentina, Brazil, Mexico (2005–2013).
- S2: Earlier records (1990–2004) → later records (2005–2013), restricted to countries observed during training.
- S3: Other countries (1990–2013) → Argentina, Brazil, Mexico (1990–2013).
- Five spatial folds: GroupKFold by country, with full temporal coverage. Each country is held out once. This is a geographic transfer assessment, not a future-year forecast.

Report R², MAE, MSE, RMSE and MAPE. MAPE is reported as a percent and excludes zero targets. Constant-target or single-observation groups have undefined R². Report group-specific error and sample counts; fold-level means and standard deviations are descriptive, not confidence intervals.

Ablations drop year, rainfall, pesticide total or temperature separately from Gradient Boosting. These describe predictive dependence under each split; they do not identify causal effects. There is no tuning or model selection on the holdouts.

## Threats to validity

Holdout populations and training sample sizes differ. Comparisons across scenarios cannot isolate the causal effect of geography or time. S3 includes other countries from the test years. S1 and S3 share held-out countries; their metrics are not independent. Pesticide totals can proxy country size; annual rainfall may be relatively static. Climate features may mask within-country variation. A country- and crop-specific persistence baseline would require careful lag construction and would not be available in truly unseen countries. The original data vintage ends in 2013; no claim about current agricultural conditions is warranted.

## Before submission

- Confirm the author's exact original data file against the recorded checksum; document the source license and upstream merge.
- Verify the temperature aggregation against original spatial measurements.
- Extend holdouts with multiple year cutoffs, independent regional groups and a matched-panel design.
- Include an out-of-sample model-selection protocol if tuning is introduced.
- Consider uncertainty with country-level resampling and a separate external dataset.
- Complete the systematic literature review and have the supervisor audit the analysis and manuscript.
