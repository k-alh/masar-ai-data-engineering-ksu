# Day 3 reflection

## Question

A fare was corrected from SAR 18 to SAR 23. If the same approved revision arrives again, should it become SAR 28? Explain why.

## My first answer

No, it should not become SAR 28. The merge operation is revision-aware and sets the target value directly to the approved revision value of SAR 23. An identical revision is simply treated as a replay, not an additive instruction to increase the fare again.

## Evidence from my run

Observed corrected_fare_sar as 23.00 and total_fare_sar as 1880.60 for 75 trips in the lab04a output metrics.

Evidence files: [day03_metrics.json](../results/day03/day03_metrics.json) (`corrected_fare_sar: 23.00`, `total_fare_sar: 1880.60`, `silver_trips: 75`) and [day03_transactions.json](../results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json), where the replay of the same revision kept the same business digest.

## What I corrected after discussion

No correction needed: my first answer matched the model answer after discussion.
