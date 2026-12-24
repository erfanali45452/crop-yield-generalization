# Dataset access and provenance

## Obtain the data

Download the combined file `yield_df.csv` from [Crop Yield Prediction Dataset (Patel)](https://www.kaggle.com/datasets/patelris/crop-yield-prediction-dataset) and place it in this directory. Review the publisher's license before redistribution. The data is excluded from version control. The earlier component CSVs are unnecessary for running the evaluation.

| Column | Description | Units |
| --- | --- | --- |
| Area | Country name | Categorical |
| Item | Crop type | Categorical |
| Year | Observation year (1990–2013) | Calendar year |
| hg/ha_yield | National crop yield | hg/ha |
| average_rain_fall_mm_per_year | Average annual rainfall | mm/year |
| pesticides_tonnes | Annual pesticide use | tonnes |
| avg_temp | Temperature | °C |

The evaluation checks required fields, finite values, year range and nonnegative yield, rainfall and pesticide totals. The primary aggregation rejects contradictory yield, rain or pesticide values in a country–crop–year group. Extra fields (including an exported index) are ignored.

## Independent reproduction input

The original notebook did not include the CSV or a dataset citation. The likely source is Patel's Kaggle dataset: a published study [identifies the same file and characteristics](https://doi.org/10.1007/s13253-026-00743-8).

The rerun used a [public mirror of yield_df.csv](https://github.com/kdeeey/cropai/blob/2e46a12ebff9a289390a1117609de22d6d1174b5/data/yield_df.csv) (Git blob `64134d5a27e6c158636518fd0f19d116c8935e5a`).

SHA-256

```
26d55ee38999672b6fcb73dbe0b18d8b80f669494a5ccb02e11cf38d1e88fb1a
```

The copy matches the original notebook's schema, 28,242 rows, 101 countries, ten crops, 23 calendar years (2003 absent) and all three original train/test row counts. This is strong compatibility evidence; the original author's local file checksum remains unknown.

## Observation audit

| Statistic | Count |
| --- | ---: |
| Source rows | 28,242 |
| Exact duplicates on the seven scientific fields | 2,310 |
| Unique country–crop–year keys | 13,130 |
| Repeated keys | 3,837 |
| Maximum rows for a key | 22 |

The primary policy removes exact duplicate rows, then averages the remaining distinct temperatures within each key. This assigns equal weight to distinct observed temperatures, not to known locations. It is a provisional aggregation and does not establish a representative national mean. The raw sensitivity run keeps every source row. See the [protocol](../docs/protocol.md).
