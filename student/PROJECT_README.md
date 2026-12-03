# My Masar Mini-Lakehouse project

## Course credit

Developed as part of **Modern Data Engineering for AI Systems (SDA-DSC-214)**, using course materials by **Meaad Al-Marri**. [SDAIA Academy](https://github.com/SDAIAAcademy). #SDAIAAcademy

Based on [the course repository](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu) and [the original Masar materials](https://github.com/almiyead-rgb/masar-modern-data-engineering).

## Business problem

Masar's feeds deliver the same trip more than once, send some trips late and later publish approved fare corrections. A report that simply counts what arrived overstates trips and fares, and two reports built at different times disagree. In my run, Bronze held 144 trip receipts for only 72 trips, and three late trips and one fare correction changed the totals after the first load.

The project supplies reconciled outputs from one trusted source: Gold demand and driver summaries, a BI star schema (one fact table and three dimensions) and AI feature and label tables built at a decision cutoff. All of them agree on 75 trips, SAR 1,880.60 and 217 distinct GPS events.

## Architecture

Source CSV and NDJSON files → **Bronze** (every receipt kept, Delta) → **Silver** (one current row per `trip_id` or `event_id`) → **Gold/BI/AI** serving release.

```mermaid
flowchart LR
    S[Source CSV and NDJSON<br/>trips, drivers, GPS] --> B[Bronze Delta<br/>every receipt kept]
    K[Kafka GPS topic] -->|Structured Streaming<br/>+ checkpoint| B
    B --> SV[Silver Delta<br/>one row per trip_id / event_id<br/>revision-aware MERGE]
    SV -.->|dbt models + tests| SV
    SV --> Q{Great Expectations<br/>quality gate}
    Q -->|fail| QR[Quarantine<br/>with reason codes]
    Q -->|pass: 75 trips| G[Gold release<br/>8 Delta products]
    SV -->|217 GPS events| G
    G --> BI[BI star schema<br/>fact_trips + 3 dimensions]
    G --> AI[AI features at cutoff<br/>+ unobserved labels]
```

- **Spark** runs every transformation and test.
- **Delta Lake** stores each layer with version history, constraints, MERGE corrections, time travel and RESTORE.
- **dbt** (dbt-spark) re-expresses the Silver logic as tested SQL models.
- **Kafka** carries the GPS stream into Bronze through checkpointed Structured Streaming.
- **Great Expectations** gates candidate data; failing rows go to quarantine with a reason code.

Computation runs in Google Colab (CPU runtime 2026.07). The recovery copy is the daily handoff ZIP kept on my Google Drive in `MyDrive/Masar_Project`. This repository holds the notebooks, notes and small reports, not the full Delta tables.

## How to run

Notebooks: [Day 1](../day01/STUDENT.ipynb), [Day 2](../day02/STUDENT.ipynb), [Day 3](../day03/STUDENT.ipynb), [Day 4](../day04/STUDENT.ipynb), [Day 5](../day05/STUDENT.ipynb).

Course code: `almiyead-rgb/masar-ai-data-engineering-ksu`, main branch (the runs did not print a commit; see [runtime_preflight.json](results/day01/runtime_preflight.json) for the environment). Environment: Colab runtime 2026.07, Python 3.12.13, OpenJDK 17, PySpark 3.5.8, delta-spark 3.3.3, dbt-core 1.9.8, dbt-spark 1.9.1, Great Expectations 1.7.0, kafka-python 2.2.15.

To continue a day: open that day's notebook in Colab, select the Python 3.12 runtime, run the setup cell, then allow the Drive mount. The notebook finds the previous day's `dayNN_handoff.zip` in `MyDrive/Masar_Project` (or accepts an upload) and restores it into a separate workspace, leaving older work unchanged.

Note on the saved notebooks: the Day 3, 4 and 5 notebooks keep all their cell outputs, but their cells show no execution numbers (`[ ]` instead of `[1]`, `[2]`, …), because they were saved to GitHub without the counters. The outputs are from our own runs: each one names our restored workspace `outputs/day01_bronze_4iazftyx`, the Day 3 outputs print the business digests `0d16e279…` and `1321d375…` found in [day03_transactions.json](results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json), the Day 4 outputs print quality run `cb975f1d…` matching the [Day 4 quality summary](results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json), and the handoff SHA-256 printed by each day's save cell identifies the archive kept on Drive.

## My observed results

| Stage | My observed result | Evidence path |
|---|---|---|
| Bronze | 144 trip receipts kept for 72 unique trips; version 0 returned 72 rows | [bronze.json](results/day01/day01_bronze_4iazftyx/reports/bronze.json), [Lab 01 notes](day01/LAB01_NOTES.md) |
| Silver and dbt | 75 trips after 3 late trips, SAR 1,875.60; replays left the business digest unchanged; dbt PASSED_DBT_NATIVE | [day02_silver.json](results/day02/day01_bronze_4iazftyx/reports/day02_silver.json), [dbt_attempt.json](results/day02/dbt_validation_a1ig_n38/reports/dbt_attempt.json) |
| Delta correction | Version 1→2: approved revision set trip SYN_T0001 to SAR 23.00 (+5.00), total SAR 1,880.60; invalid writes rejected; OPTIMIZE 4→1 files; RESTORE checked | [day03_transactions.json](results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json), [Lab 04 notes](day03/LAB04_NOTES.md) |
| Streaming and quality | 219 Kafka receipts, 217 unique events across restart, replay and late phases; mixed candidate failed GX, 7 rows quarantined, 75 approved | [streaming.json](results/day04/day01_bronze_4iazftyx/reports/day04_stream_latest.json), [quality.json](results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json) |
| AI/BI and final release | 8 products; BI 75 trips, SAR 1,880.60 (25 per zone); 3 feature rows; 3 labels NULL (unobserved); injected failure left the last release live | [day05_serving_latest.json](results/day05/day01_bronze_4iazftyx/reports/day05_serving_latest.json), [day05_recovery.json](results/day05/day01_bronze_4iazftyx/reports/day05_recovery.json) |

## Five daily reflections

- [Day 1](day01/REFLECTION.md)
- [Day 2](day02/REFLECTION.md)
- [Day 3](day03/REFLECTION.md)
- [Day 4](day04/REFLECTION.md)
- [Day 5](day05/REFLECTION.md)

## Governance and limitations

All data is the course's synthetic MASAR_SMALL_V1 fixture (driver ids such as `SYN_D001`); no real people or trips are involved, which is why this repository can be public. Purpose, ownership, lineage, access and retention are recorded in [GOVERNANCE.md](GOVERNANCE.md), and the architecture choice in [DECISIONS.md](DECISIONS.md).

Executed controls: Bronze receipt retention, Silver deduplication, Delta constraints and schema enforcement, the Great Expectations gate with quarantine, Kafka checkpointing, release-pointer recovery and the serving checks. Design decisions only (not enforced in code): role-based access and the retention periods.

Limitations: the dataset is tiny and one writer, one Kafka broker and one Spark session were used, so there are no claims about production scale, concurrency or failover. The AI tables are features and unobserved labels only; no model was trained and no accuracy is claimed, and no future target was observed. Power BI was not connected.

## Final version

Repository URL: https://github.com/k-alh/masar-ai-data-engineering-ksu

Branch: main

Commit SHA: the latest commit on `main` at submission (copy it from the repository's commit history when submitting).
