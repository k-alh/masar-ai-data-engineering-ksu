# Day 2 — Lab 03 evidence notes

## Identity

- Lab: 03, staging and incremental Silver
- Run date (UTC): 2026-11-30
- Code commit: not recorded in this workspace
- Environment: Google Colab, Python 3.12.13, Spark 3.5.8
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day02/STUDENT.ipynb`](../../day02/STUDENT.ipynb): Lab 03a staging, Lab 03b incremental Silver and the Lab 03 dbt run, on workspace `outputs/day01_bronze_4iazftyx`.

## Evidence and interpretation

Reports: [staging](../results/day02/day01_bronze_4iazftyx/reports/day02_staging_latest.json), [Silver](../results/day02/day01_bronze_4iazftyx/reports/day02_silver.json), [final rows](../results/day02/day01_bronze_4iazftyx/reports/day02_expected_vs_actual.json), [dbt](../results/day02/dbt_validation_a1ig_n38/reports/dbt_attempt.json) and [metrics](../results/day02/day02_metrics.json).

- Staging: 144 trip receipts, 6 drivers, 216 GPS events, covering 72 unique base trips. All staging checks passed.
- Silver: 75 rows, one current row per `trip_id`, final fare total SAR 1875.60. All Silver checks passed.
- The 3 late trips add SAR 81.00 and are dated 2026-06-01 (local trip date). Trips by date: 2026-06-01: 27, 2026-06-02: 24, 2026-06-03: 24.
- dbt: status PASSED_DBT_NATIVE.

| dbt phase | Rows | Fare total (SAR) |
|---|---|---|
| base | 72 | 1794.60 |
| rerun | 72 | 1794.60 |
| late | 75 | 1875.60 |
| late_replay | 75 | 1875.60 |

This shows the results match the course's independent expected values for this fixed dataset. It does not show behaviour with concurrent writers, corrected fares or production data volumes.

## Rerun and recovery

| Silver scenario | Bronze receipts | Silver rows | Delta version |
|---|---|---|---|
| base_and_replay | 144 | 72 | 0 |
| same_input_rerun | 144 | 72 | 0 |
| late_batch | 147 | 75 | 1 |
| same_batch_retry | 147 | 75 | 1 |
| intentional_redelivery | 150 | 75 | 1 |

The first two scenarios have the same business digest, and so do the last three. Replaying data changes receipts or delivery history without changing Silver's business content.

## Decision and next step

Decision: keep every receipt in Bronze and keep one row per `trip_id` in Silver, so redelivery cannot inflate trip counts or fares. Limitations: the batch check assumes a single writer; this Day 2 MERGE rejects changed values for an existing trip; the dbt incremental filter looks back only 3 days of ingestion time unless all history is reprocessed. Next step: apply the Day 3 correction policy.

## Daily question

See [REFLECTION.md](REFLECTION.md).
