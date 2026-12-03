# Day 5 — Lab 08 evidence notes

[Course home](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu)

## Identity

- Lab: 08, BI and AI consumption of the serving release
- Run date: 2026-12-02
- Code commit: not recorded in this workspace
- Environment: Google Colab runtime 2026.07, Python 3.12.13, Spark 3.5.8, delta-spark 3.3.3
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day05/STUDENT.ipynb`](../../day05/STUDENT.ipynb): the Lab 08 cell (`run_serving_lab`), serving run `d13b0b73be5b4961b074bf04f8fe41be` reading release `346ad53d18f2461e9a82c26162722b96` from Lab 07. Spark executed; no section was skipped. Power BI itself was not connected.

## Evidence and interpretation

Reports: [serving summary](../results/day05/day01_bronze_4iazftyx/reports/day05_serving_latest.json), [CSV exports](../results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/) and [metrics](../results/day05/day05_metrics.json).

BI reporting query, one row per zone:

| Zone | Trips | Fare (SAR) |
|---|---|---|
| Z_DAMMAM | 25 | 670.40 |
| Z_JEDDAH | 25 | 625.20 |
| Z_RIYADH | 25 | 585.00 |
| Total | 75 | 1880.60 |

This reconciles with the Day 3 corrected Silver total (75 trips, SAR 1880.60) and with the 217 GPS events from Day 4. All 16 serving checks passed, including `fact_grain_75`, `foreign_keys_valid`, `gold_fact_totals_match`, `events_aggregated_before_join`, `group_grains_reconcile`, `feature_availability_checked`, `feature_label_keys_aligned` and `labels_not_fabricated`.

AI feature (Z_DAMMAM): as of `2026-06-04T03:05:00Z`, predicting `04:00`, using the window from `2026-06-03T03:05:00Z`: `completed_trips_24h` 8, `avg_duration_seconds_24h` 1470.00, `history_available` True, latest source time used `03:00:00Z`. Jeddah also had 8 trips (1350.00 s).

Why the target cannot be an input: `completed_trips_24h` counts only trips whose data was available before the cutoff (latest source time 03:00 is before 03:05). `target_trip_count` describes the 04:00 hour, which has not happened at the cutoff. Using it as an input would leak the answer into the model and make it look better than it could be in real use. All three labels are `NULL` with status `UNOBSERVED` (`label_status: UNOBSERVED_NOT_ZERO`): unknown, not a measured zero.

The report lists what it does not prove: model training or accuracy, Power BI connector execution, public deployment and full course approval.

## Rerun and recovery

Each export has a row count and SHA-256 in the serving report (for example `bi_fact_trips.csv` 75 rows, `16c8ac0b…`). CSV nulls are written as empty fields, so the empty `target_trip_count` cells are NULLs, not zeros. The serving run was not repeated; repeatability of the content comes from Lab 07, where both releases had identical table hashes.

## Decision and next step

Decision: serve BI from the trip-grain fact table and AI from the cutoff-based feature table, and keep future labels NULL until they are observed. Limitation: three feature rows from one cutoff are enough to check the contract but not to train or evaluate a model. Next step: finish the project README and submit the repository.

## Daily question

See [REFLECTION.md](REFLECTION.md).
