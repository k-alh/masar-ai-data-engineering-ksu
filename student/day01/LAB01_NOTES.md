# Day 1 — Lab 01 evidence notes

[Course home](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu)

## Identity

- Lab: 01, land and inspect raw feeds
- Run date: 2026-11-30
- Code: `almiyead-rgb/masar-ai-data-engineering-ksu`, main branch. The run output did not print the commit; `e5d3d6977e9ae159b2df23e6d41625fd1029131f` was the branch head when these notes were written.
- Environment: Google Colab, Python 3.12.13, OpenJDK 17.0.19, Spark 3.5.8, delta-spark 3.3.3
- Dataset: MASAR_SMALL_V1, manifest SHA-256 `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day01/STUDENT.ipynb`](../../day01/STUDENT.ipynb): environment setup, Drive and project setup, source inspection, business-key check and Bronze ingestion with verification. The saved outputs show no errors and a new workspace (`outputs/day01_bronze_4iazftyx`). The dependency preflight reported no missing packages.

## Evidence and interpretation

Evidence: [bronze.json](../results/day01/day01_bronze_4iazftyx/reports/bronze.json) and [source_inspection.json](../results/day01/day01_bronze_4iazftyx/reports/source_inspection.json).

- Bronze holds 144 trip receipts (72 in `base_001`, 72 in `replay_002`), 72 distinct trips, 6 drivers and 216 GPS events. All seven Bronze checks passed.
- Grain: one Bronze trip row is one trip record as received in one delivery batch. `trip_id` identifies the business trip; `_batch_id` identifies the delivery.
- Business-key task: the notebook's key check printed `Chosen key: trip_id`, `Distinct values: 72`. `driver_id` cannot be the key: the source has only 6 drivers, each driving many trips, so it identifies the driver, not the trip, and would count 6 instead of 72.
- This shows that source values and source file hashes were preserved, real Delta files and logs exist, and the first 72-row snapshot can still be read.
- This does not show that the values are accurate for the business, that privacy requirements are met, or that ingestion is exactly-once.

Quality risks:

1. **Observed:** 10 of the 72 source trip rows have city labels with extra spaces and lower case (` riyadh ` 4, ` jeddah ` 3, ` dammam ` 3). Bronze keeps them unchanged; Silver should normalise them.
2. **Possible:** counting or summing directly from Bronze would double-count redelivered trips.
3. **Possible:** CSV values are stored as strings, so a malformed fare or timestamp could enter Bronze and fail only at typing in Silver.

No duplicate keys, missing top-level fields, broken trip or driver links, or invalid coordinates were found in the base source files.

## Rerun and recovery

The repeat test was an intentional redelivery of the trip file. Trip rows grew from 72 (Delta version 0) to 144 (version 1) while distinct trips stayed at 72. Both batches have the same payload digest, `7257378390b1239dd31bb94fb9f8277f0bba15044b797f639cd31a094dd966ba`, so their source content is equal. Delivery metadata (`_batch_id`, `_ingested_at`) is excluded from that comparison because it is set separately for each delivery. Version 0 still returns 72 rows. A second full notebook run was not recorded.

## Decision and next step

Decision: keep both deliveries in Bronze and apply the business-key rule in Silver, so the arrival history stays visible. Limitation: the repeated-batch guard works for this single-writer lab only, and each table commits in its own transaction. Next step: build typed, deduplicated Silver tables.

## Daily question

See [REFLECTION.md](REFLECTION.md).
