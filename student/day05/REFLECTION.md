# Day 5 reflection

## Question

Your BI fact table has 75 rows, while the AI feature table has three. Does this show that 72 trips were lost? Explain what a row represents in each table.

## My first answer

No, data was not lost. The tables have different grains: the BI fact table has one row per individual trip (75 trips total), whereas the AI feature table has one row per zone/cutoff/prediction hour combination (3 combinations total).

## Evidence from my run

Observed 75 rows in bi.fact_trips and 3 rows in ai.zone_hourly_features from the metrics dictionary.

Evidence files: [day05_metrics.json](../results/day05/day05_metrics.json) (`bi.fact_trips: 75`, `ai.zone_hourly_features: 3`), [bi_fact_trips.csv](../results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/bi_fact_trips.csv) and [ai_zone_hourly_features.csv](../results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/ai_zone_hourly_features.csv).

## What I corrected after discussion

No correction needed: my first answer matched the model answer after discussion.
