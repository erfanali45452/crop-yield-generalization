# How well do crop yield models travel across countries and years?

Seven regression models estimate crop yield using crop type, year, rainfall, pesticide use and temperature. The study asks how performance changes when a model encounters a new country, a later year, or both.

[Original notebook](notebooks/Crop_Yield_Generalization.ipynb) · [Data guide](data/README.md) · [Evaluation code](evaluate.py) · [Historical scores](results/tables/historical.csv)

## What the original experiments found

Random Forest achieved R² of **0.9020** on later years in familiar countries. Its score fell to **0.3312** on the three unseen countries across all years. Gradient Boosting led that geographic test at **0.6164**. The test populations differ, so the gap alone cannot isolate the effect of geography.

![Historical test R² for seven models on three holdouts](results/figures/holdouts.svg)

| Experiment | Training observations | Test observations | Highest test R² |
| --- | --- | --- | --- |
| S1 · New countries and years | 96 countries through 2004 | Argentina, Brazil and Mexico from 2005 | XGBoost · 0.7154 |
| S2 · Later years | 99 countries through 2004 | Same countries from 2005 | Random Forest · 0.9020 |
| S3 · New countries | 98 other countries, all years | Argentina, Brazil and Mexico, all years | Gradient Boosting · 0.6164 |

The original table contains 28,242 rows, 101 countries and 10 crops across 1990–2013, with 2003 absent. The chart and CSV use the final comparison in notebook cell 130. The CSV converts the S1 MAPE fraction to percent using the displayed precision. The archived notebook retains its original mixed-unit summaries. Avoid using those summaries for comparisons.

### Where predictions missed

The original S1 XGBoost predictions had a mean absolute error of 8,663 hg/ha for paddy rice and 61,368 hg/ha for yams. Crop yields differ in scale, so compare percentage errors too. The corresponding mean absolute percentage errors were 18.6% and 64.9%.

<details>
<summary>Inspect the original XGBoost predictions and residuals for S1</summary>

![Actual versus predicted yields](results/figures/predictions.png)
![Residuals by predicted yield](results/figures/residuals.png)

</details>

## Run the revised evaluation

Use Python 3.12 from the repository root. Create a virtual environment with `python -m venv .venv` and activate it. On Windows PowerShell use `.venv\Scripts\Activate.ps1`. On macOS or Linux use `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The tests use synthetic data. To run the study, supply [the input CSV](data/README.md) and run

```bash
python evaluate.py data/yield_df.csv --folds 5
```

Each run replaces `results/runs/scores.csv`. Omit `--folds 5` to run only S1–S3. The optional folds hold out each country once across the full period. They measure geographic transfer separately from the three fixed scenarios.

## How the revised analysis works

1. Validate the input and reduce repeated records to one observation per country, crop and year. The [data guide](data/README.md) explains the temperature assumption.
2. Split before preprocessing. Use country only for grouping. Fit crop encoding on training data and standardize numeric features for KNN using training statistics.
3. Fit all seven models separately in each split. Report R², MAE, MSE, RMSE and MAPE. MAPE excludes zero targets and records the denominator as `mape_n`. MAE and RMSE use hg/ha.
4. Keep the three-country S3 definition fixed. The earlier exploratory five-country run in the Colab notebook is excluded from the historical comparison.

**Verification status** — The revised pipeline has passed synthetic tests. Its results on the original data remain unverified. Aggregation and scaling can change scores. The original Colab notebook is an archive and uses local Colab paths and optional Google Sheets integrations.

## Interpretation limits

The annual inputs may only be available after harvest. These experiments assess yield estimation with supplied covariates. Pre-harvest forecasting would require dated inputs available by the prediction deadline. The three fixed test countries also limit claims about worldwide transfer. Compare the additional spatial folds and investigate country-level errors before selecting a model.
