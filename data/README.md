# Input data

Place the combined file at `data/yield_df.csv`. The original notebook loads four earlier files into the same variable before replacing it with this combined table. The revised script only needs the combined CSV.

| Required column | Meaning |
| --- | --- |
| Area | Country name, including Argentina, Brazil and Mexico |
| Item | Crop name |
| Year | Integer year from 1990 to 2013 |
| hg/ha_yield | Yield in hectograms per hectare |
| average_rain_fall_mm_per_year | Annual rainfall in millimetres |
| pesticides_tonnes | Pesticide use in tonnes |
| avg_temp | Temperature in degrees Celsius |

The script ignores extra columns, including the exported index. Missing values, non-finite numbers and conflicting yields, rainfall or pesticide totals within a country–crop–year stop the run.

## Repeated observations

Notebook cell 56 shows 11 rows for Brazilian maize in 2009. All share yield 37,145 hg/ha. Several temperatures repeat. Counting every row gives some national yields more weight.

The revised script removes identical records on the seven fields and averages the remaining distinct temperatures within each key. This is a provisional sensitivity analysis. Equal temperatures may come from different locations. Check the raw weather records and station coverage before treating the mean as a national estimate.

## Provenance

The repository does not provide the original CSV, its release identifier, upstream merge procedure or redistribution terms. Record the source URL, version, license and file checksum before publishing a replication. Local CSVs are ignored by Git.
