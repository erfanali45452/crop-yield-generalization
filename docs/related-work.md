# Research positioning

## Question

How do familiar-country future-year, unseen-country, and joint country/year holdouts differ in predictive performance for fixed crop-yield regressors with the same contemporaneous inputs? Does the observation-unit policy materially affect scores?

This is a comparative evaluation, not a new architecture. A publication-level novelty claim would require a systematic search, explicit inclusion criteria, and further comparisons.

| Literature | Relevance | What this repository evaluates |
| --- | --- | --- |
| [Roberts et al. (2017), Ecography](https://doi.org/10.1111/ecog.02881) | Structured cross-validation accounts for dependence among spatial and temporal observations. | Explicit country and year holdouts. |
| [Stracqualursi (2026), JABES](https://doi.org/10.1007/s13253-026-00743-8) | Uses the same named Kaggle dataset for predicting departures from regional baseline yields with an ensemble and uncertainty quantification. | Absolute yield estimation with fixed regressors, including unseen-country partitions. No comparison of headline scores across different endpoints. |
| [Gill et al. (2026), World](https://doi.org/10.3390/world7070111) | Uses a temporal holdout, lagged yields and climate sensitivity analysis on the national crop panel. | Evaluates transfer without country identifiers or lagged yield, including a spatial holdout. |

These sources show that crop yield forecasting, temporal validation, and spatial structure are established topics. The three-scenario comparison and sensitivity to repeated records are the specific questions studied here. This small reading set does not establish that the research is novel.

## Next literature review

Search Scopus, Web of Science, Google Scholar or OpenAlex for combinations of crop yield, cross-country transfer, spatial holdout, temporal holdout, domain generalization, national panel, and duplicate observations. Record queries and screening decisions; examine the closest papers' split definitions and baselines. Do not claim a gap solely from the three references above.
