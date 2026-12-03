# Day 2 reflection

## Question

Silver contains 75 trips after three late arrivals. If you deliver the same late file again, should Silver contain 78 trips? Explain the key used by your pipeline.

## My first answer

No. Silver should stay at 75 trips. The pipeline keys Silver on trip_id and keeps one row per trip. Delivering the same late file under a new batch ID adds receipts to Bronze, but those trip IDs already exist in Silver, so the MERGE inserts nothing.

## Evidence from my run

base_and_replay: 144 receipts, 72 Silver trips; same_input_rerun: 144 receipts, 72 Silver trips; late_batch: 147 receipts, 75 Silver trips; same_batch_retry: 147 receipts, 75 Silver trips; intentional_redelivery: 150 receipts, 75 Silver trips (reports/day02_silver.json)

Evidence files: [day02_silver.json](../results/day02/day01_bronze_4iazftyx/reports/day02_silver.json) and [day02_metrics.json](../results/day02/day02_metrics.json).

## What I corrected after discussion

No correction needed: my first answer matched the model answer after discussion.
