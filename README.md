# Evaluating Spatial and Temporal Generalization of Machine Learning Models for Crop Yield Prediction

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB)
![Experiments](https://img.shields.io/badge/Evaluation-spatial%20%26%20temporal-147D73)
![Tests](https://img.shields.io/badge/Local%20tests-9%20passed-238636)

A comparative machine learning study of national crop yield estimation under geographic and temporal distribution shift. Seven regressors and a training-only crop-mean baseline are evaluated using country and year holdouts, with an audit of repeated observations and sensitivity to data aggregation.

**28,242 source rows · 101 countries · 10 crops · 13,130 unique country–crop–year keys**

[Research questions and protocol](docs/protocol.md) · [Data provenance](data/README.md) · [Reproduce](docs/reproduce.md) · [Related work](docs/related-work.md) · [Results notebook](notebooks/Research_Results.ipynb)

## Abstract

Crop yield models may encounter different climates, agricultural practices and crop distributions when deployed outside their training population. This study evaluates absolute national crop yield estimation (hg/ha) under three fixed transfer scenarios and five country-group folds. The primary analysis assigns one observation per country, crop and year; a raw-row sensitivity analysis retains the original weighting. On the aggregated panel, Gradient Boosting attained test R² of 0.831 under joint geographic and temporal shift and 0.853 on unseen countries across the full period. Bagging led temporal-only testing at 0.892. However, the crop-mean baseline outperformed every learned regressor in the raw-row S1 and S3 tests. The results indicate sensitivity to the observation unit and the importance of simple baselines. These are conditional yield estimates using supplied annual inputs, not verified pre-harvest forecasts.

## Research design

| Scenario | Training set | Test set | Unique-key counts (train/test) |
| --- | --- | --- | ---: |
| S1 · Joint transfer | Other countries, 1990–2004 | Argentina, Brazil, Mexico, 2005–2013 | 7,517 / 225 |
| S2 · Temporal transfer | Countries observed through 2004 | Same countries, 2005–2013 | 7,867 / 5,225 |
| S3 · Geographic transfer | Other countries, 1990–2013 | Argentina, Brazil, Mexico, 1990–2013 | 12,555 / 575 |
| Spatial folds | Four groups of countries | Remaining group, all years | Varies by fold |

```mermaid
flowchart LR
    A[National crop panel] --> B[Validate schema and audit keys]
    B --> C[Aggregate repeated records]
    B --> D[Raw row sensitivity]
    C --> E[Country and year holdouts]
    D --> E
    E --> F[Fit preprocessing on training data]
    F --> G[Seven regressors and crop mean]
    G --> H[Evaluate holdout errors]
```

Inputs: crop identity, year, annual rainfall, annual pesticide use and mean temperature. Country is reserved for grouping. Models: Linear Regression, Random Forest, Gradient Boosting, XGBoost, KNN, Decision Tree and Bagging Regressor. Categorical encoding and KNN feature scaling are fitted exclusively on training data.

## Results

### Fixed holdouts

![Test R² for seven regressors and a crop mean baseline, comparing aggregated and raw row analyses](results/figures/reproduced_holdouts.png)

**Primary analysis (one observation per key):**

| Model | S1 R² | S2 R² | S3 R² |
| --- | ---: | ---: | ---: |
| Crop mean baseline | 0.6588 | 0.5258 | 0.7701 |
| Linear Regression | -0.4642 | 0.5692 | 0.1662 |
| Random Forest | 0.6144 | 0.8913 | 0.4859 |
| Gradient Boosting | **0.8305** | 0.7500 | **0.8533** |
| XGBoost | 0.5875 | 0.8848 | 0.6552 |
| KNN | 0.4651 | 0.6997 | 0.3673 |
| Decision Tree | 0.0151 | 0.8414 | -0.0526 |
| Bagging Regressor | 0.6110 | **0.8915** | 0.4745 |

The S1 and S3 Gradient Boosting MAEs were 22,127 and 18,974 hg/ha, respectively. The S2 Bagging MAE was 14,634 hg/ha. All metrics, including MAPE in percent, are available in the [complete tables](results/README.md).

### Geographic robustness

![Individual test R² scores and means across five spatial folds](results/figures/spatial_folds.png)

Gradient Boosting achieved a mean R² of 0.640 (fold standard deviation 0.108), compared with 0.519 (0.049) for the crop-mean baseline. This descriptive comparison helps contextualize the favorable three-country result. It does not establish statistically significant superiority.

### Observation policy matters

The matched public input contains 2,310 exact duplicates and 3,837 repeated country–crop–year keys. On the unaggregated rows, the training-only crop-mean baseline achieved S1 R² of 0.791 and S3 R² of 0.804, exceeding all seven learned regressors in those tests. KNN scaling and the aggregate unit also change model comparisons. This is evidence of sensitivity to dataset structure, not proof that the aggregation represents true national weather exposure.

## Reproduction

Use Python 3.12, then follow the [environment setup and reproduction guide](docs/reproduce.md). Obtain the separately distributed [input CSV](data/README.md) before running.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python evaluate.py data/yield_df.csv --folds 5 --ablations --output results/runs/aggregate
python evaluate.py data/yield_df.csv --policy raw --output results/runs/raw
python scripts/summarize.py
```

The recorded rerun uses a public mirror with a matching schema, row counts and original split sizes. All 18 non-KNN historical R² values agree within 0.000001 on raw rows. The original author's local CSV checksum is not available. See the [input audit and SHA-256](data/README.md) and published run manifests.

## Repository structure

```text
data/                 Dataset acquisition, schema and provenance
docs/                 Protocol, related work and reproduction guide
notebooks/            Original archive and revised results walkthrough
src/crop_yield/       Data validation, models, evaluation and metrics
scripts/              Reproducible analysis figures and tables
results/              Recorded metrics, run manifests and figures
tests/                Validation, leakage checks and synthetic model tests
evaluate.py           Command-line experiment runner
requirements.txt      Pinned direct dependencies
```

Nine local tests passed. The original notebook is archived unchanged and retains its original mixed-unit MAPE summaries and Colab paths. Use the revised results for new analysis. No raw input or individual prediction records are redistributed.

## Related work and limitations

Structured validation is motivated by [Roberts et al. (2017)](https://doi.org/10.1111/ecog.02881). Work using the same named crop panel has examined yield anomalies and ensemble uncertainty ([Stracqualursi, 2026](https://doi.org/10.1007/s13253-026-00743-8)) and temporal prediction with lagged yield and climate analysis ([Gill et al., 2026](https://doi.org/10.3390/world7070111)). See [research positioning](docs/related-work.md); novelty has not been established by a systematic literature review.

The study is exploratory. Annual inputs can be available only after harvest. The temperature aggregation is provisional, and fixed test populations differ across scenarios. Future work includes matched geographic and temporal comparisons, more year cutoffs, stronger baselines, external validation, and uncertainty assessment. See the [research protocol](docs/protocol.md) for submission prerequisites.

**Status:** undergraduate research implementation and reproducible independent analysis; not a peer-reviewed paper. Cite the repository URL and commit when reusing results. Confirm attribution and licensing with project contributors before redistribution.
