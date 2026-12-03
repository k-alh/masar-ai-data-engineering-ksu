# Day 5 — Lab 07 evidence notes

[Course home](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu)

## Identity

- Lab: 07, validated Gold/serving release with an injected failure and recovery
- Run date: 2026-12-02
- Code commit: not recorded in this workspace
- Environment: Google Colab runtime 2026.07, Python 3.12.13, OpenJDK 17.0.19, Spark 3.5.8, delta-spark 3.3.3
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day05/STUDENT.ipynb`](../../day05/STUDENT.ipynb): the Lab 07 cell (`run_recovery_exercise`) on workspace `outputs/day01_bronze_4iazftyx`, restored from the Day 4 handoff into a separate workspace. Spark executed (`engine_executed: true`); dbt and Kafka were not used in this lab, and nothing was skipped.

## Evidence and interpretation

Reports: [recovery summary](../results/day05/day01_bronze_4iazftyx/reports/day05_recovery.json), [failed candidate](../results/day05/day01_bronze_4iazftyx/reports/day05_failures/8454c05381da4da2974b295f67b347f5.json), [latest release pointer](../results/day05/day01_bronze_4iazftyx/reports/day05_gold_latest.json) and the two release manifests ([3d1e…](../results/day05/day01_bronze_4iazftyx/mini_lakehouse/serving_releases/3d1e377002e444c68482c4228057ca89/release.json), [346a…](../results/day05/day01_bronze_4iazftyx/mini_lakehouse/serving_releases/346ad53d18f2461e9a82c26162722b96/release.json)).

- Inputs: trusted Silver trips from the Day 4 quality run (75 rows) and Silver GPS events from the Day 4 stream (217 rows), both Delta version 0. As-of cutoff `2026-06-04T03:05:00Z`.
- Eight products, each committed as its own Delta table at version 0:

| Product | Rows | Grain |
|---|---|---|
| gold.zone_hourly_demand | 75 | zone and hour |
| gold.driver_daily | 18 | driver and local trip date |
| bi.fact_trips | 75 | one trip |
| bi.dim_zone | 3 | one zone |
| bi.dim_driver | 6 | one driver |
| bi.dim_date | 3 | one date |
| ai.zone_hourly_features | 3 | zone, cutoff and prediction hour |
| ai.zone_hourly_labels | 3 | zone and prediction hour |

- Injected failure: run `8454c053…` raised `InjectedFailure` ("Deliberate failure after table 1") after writing only `gold.zone_hourly_demand`. `committed_release_exists: false` and `previous_pointer_preserved: true`, so consumers kept reading the earlier valid release.
- All four recovery checks passed: `injected_failure_observed`, `previous_release_preserved`, `rebuild_has_new_identity`, `content_equal`.

This shows that a partly written candidate is never published and the last good release stays available. The manifest lists what it does not prove: global multi-table atomicity, concurrent publisher safety, production-scale performance and dbt execution.

## Rerun and recovery

The first release (`3d1e3770…`) and the rebuild (`346ad53d…`) have different run ids and storage paths, but every one of the eight tables has the same `content_sha256` in both manifests (for example `bi.fact_trips` `7bb537f7…`, `ai.zone_hourly_features` `e03e5508…`). Only `run_id` and the table paths differ. So the business content is equal while the release identity is new. The latest pointer names `346ad53d…` (manifest SHA-256 `ec245445…`). The report notes this ran in the same Spark session, so it is not the independent fresh-environment validation.

## Decision and next step

Decision: publish by writing a complete new release and only then moving the pointer, never by overwriting tables in place, so a failed run leaves the last good release live. Limitation: each table commits on its own, so atomicity comes from the pointer switch, and only one publisher was tested. Next step: Lab 08 consumes this release for BI and AI.

## Daily question

See [REFLECTION.md](REFLECTION.md).
