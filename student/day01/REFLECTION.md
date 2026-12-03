# Day 1 reflection

## Question

Bronze contains 144 trip receipt rows, but only 72 unique trip IDs. How many business trips do you have, and why should the raw receipt history be retained?

## My first answer

There are 72 unique business trips. Retaining the raw history ensures Bronze preserves the full delivery lineage so downstream stages can handle deduplication explicitly.

## Evidence from my run

Observed 144 bronze_trip_receipts and 72 unique_trips from the Day 1 metrics report.

Evidence files: [day01_metrics.json](../results/day01/day01_metrics.json) (`bronze_trip_receipts: 144`, `unique_trips: 72`) and [bronze.json](../results/day01/day01_bronze_4iazftyx/reports/bronze.json).

## What I corrected after discussion

No correction needed: my first answer matched the model answer after discussion.
