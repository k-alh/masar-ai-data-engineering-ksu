# Masar Mini-Lakehouse

A five-day data-engineering project that turns messy transport feeds into trusted, reconciled data for BI reports and AI features. It keeps every raw delivery, removes duplicates, applies late trips and approved fare corrections, streams GPS events through Kafka, blocks bad data with a quality gate, and publishes eight tested data products.

**Course:** Modern Data Engineering for AI Systems (SDA-DSC-214) · SDAIA Academy · King Saud University

**Team:** Khalid Alhaidary · Naif Alsmari

**📄 [Full project write-up](student/PROJECT_README.md)** · **✅ [Rubric compliance matrix](student/RUBRIC_COMPLIANCE.md)** · [Notebooks](#notebooks-and-notes) · [Daily reflections](#notebooks-and-notes)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/dashboard-dark.png">
  <img alt="Final release summary: 75 trusted trips, SAR 1,880.60 reconciled fares, 217 unique GPS events, 8 data products, 7 rows quarantined" src="student/charts/dashboard.png">
</picture>

## Project overview

Masar's feeds deliver the same trip more than once, send some trips late and later publish approved fare corrections. A report that simply counts what arrived overstates trips and fares, and two reports built at different times disagree. Our pipeline fixes that with a Bronze → Silver → Gold lakehouse in which every number can be traced back to its source.

All data is the course's fixed synthetic dataset `MASAR_SMALL_V1` (IDs such as `SYN_D001`). Every figure below comes from our own Colab runs and is saved under [`student/results/`](student/results/).

## Architecture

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

| Tool | Role in the project |
|---|---|
| **PySpark** | Runs every transformation and check |
| **Delta Lake** | Stores each layer with version history, constraints, MERGE, time travel and RESTORE |
| **dbt** (dbt-spark) | Re-expresses the Silver logic as tested SQL models |
| **Kafka** | Carries the GPS stream into Bronze through checkpointed Structured Streaming |
| **Great Expectations** | Gates every candidate; failing rows go to quarantine with a reason code |

## Key results

### Day 1: Bronze and architecture

The trips file was delivered twice. Bronze kept all **144 receipts** for **72 unique trips**, and Delta version 0 still returns the first 72 rows.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/cost_model-dark.png">
  <img alt="Cost model: scheduled runs cost 185 TU per month at 2 work hours per day against 1,460 TU always-on; break-even at 23.25 hours per day" src="student/charts/cost_model.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/benchmark-dark.png">
  <img alt="Scan benchmark: CSV median 0.242 seconds, Delta version 0 median 2.008 seconds, same 72-row result" src="student/charts/benchmark.png">
</picture>

Decision: a scheduled lakehouse with Delta tables. We chose Delta for its history and reliability, not for speed. See [DECISIONS.md](student/DECISIONS.md) and [BENCHMARKS.md](student/BENCHMARKS.md).

### Day 2: Silver, late arrivals and dbt

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/bronze_vs_silver-dark.png">
  <img alt="Bronze receipts grow from 144 to 150 across five scenarios while Silver trips stay at 72 and then 75" src="student/charts/bronze_vs_silver.png">
</picture>

| dbt phase | Rows | Fare total (SAR) |
|---|---:|---:|
| base | 72 | 1,794.60 |
| rerun | 72 | 1,794.60 |
| late | 75 | 1,875.60 |
| late_replay | 75 | 1,875.60 |

dbt status: `PASSED_DBT_NATIVE` ([dbt_attempt.json](student/results/day02/dbt_validation_a1ig_n38/reports/dbt_attempt.json)).

### Day 3: Delta corrections, constraints and history

An approved revision corrected trip `SYN_T0001` from SAR 18.00 to **SAR 23.00**. Replaying the same revision, or a stale older one, adds a commit but never changes the value again.

| Silver step | Delta version | Rows | Fare total (SAR) | Business digest |
|---|---:|---:|---:|---|
| before correction | 1 | 75 | 1,875.60 | `0d16e279…` |
| after correction | 2 | 75 | 1,880.60 | `1321d375…` |
| replay of the same revision | 3 | 75 | 1,880.60 | `1321d375…` (unchanged) |
| stale older revision | 4 | 75 | 1,880.60 | `1321d375…` (unchanged) |

Also shown: a CHECK-constraint violation and an unexpected column were rejected with the table unchanged; OPTIMIZE compacted 4 files into 1 with the same values; a DELETE was undone with RESTORE; VACUUM ran as a dry run only ([day03_transactions.json](student/results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json)).

### Day 4: Kafka streaming and the quality gate

| Stream phase | Kafka messages kept in Bronze | Unique GPS events |
|---|---:|---:|
| base | 216 | 216 |
| restart from checkpoint | 216 | 216 |
| replay of 2 messages | 218 | 216 |
| late event | **219** | **217** |

All four phases used one checkpoint and one query ID, so the restart continued instead of re-reading ([streaming report](student/results/day04/day01_bronze_4iazftyx/reports/day04_stream_latest.json)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/quality_gate-dark.png">
  <img alt="Quality gate: an 82-row candidate was rejected; 7 rows were quarantined with one reason each and 75 rows were approved after a clean recheck" src="student/charts/quality_gate.png">
</picture>

### Day 5: Gold, BI and AI products

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="student/charts/bi_by_zone-dark.png">
  <img alt="BI fact table fares by zone: Dammam SAR 670.40, Jeddah SAR 625.20, Riyadh SAR 585.00, 25 trips each, total SAR 1,880.60" src="student/charts/bi_by_zone.png">
</picture>

| Product | Rows | One row is… |
|---|---:|---|
| `gold.zone_hourly_demand` | 75 | a zone and UTC trip-start hour |
| `gold.driver_daily` | 18 | a driver and local trip date |
| `bi.fact_trips` | 75 | one trip |
| `bi.dim_zone` / `bi.dim_driver` / `bi.dim_date` | 3 / 6 / 3 | one zone / driver / date |
| `ai.zone_hourly_features` | 3 | a zone, decision cutoff and prediction hour |
| `ai.zone_hourly_labels` | 3 | a zone and prediction hour (all `NULL`, status `UNOBSERVED`) |

The AI features only use trips available before the cutoff (`2026-06-04T03:05:00Z`). The future target is still unknown, so the labels stay `NULL` (unknown), not `0`. An injected failure during publishing left the previous release live, and the rebuild produced identical table hashes ([recovery report](student/results/day05/day01_bronze_4iazftyx/reports/day05_recovery.json), [CSV exports](student/results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/)).

## Technical pipeline

1. Inspect the source files and land every delivery in Bronze Delta tables with batch IDs and source hashes.
2. Compare the cost of always-on and scheduled compute, and benchmark CSV against Delta.
3. Stage and type the data, then build Silver with one row per `trip_id`. Retries and redeliveries change Bronze only.
4. Re-express the Silver logic as dbt models with tests and source freshness checks.
5. Apply approved fare corrections with a revision-aware MERGE, and prove rejected writes leave the table unchanged.
6. Practise schema evolution, OPTIMIZE, RESTORE and VACUUM on isolated copies.
7. Stream GPS events from Kafka into Bronze with a checkpoint, then restart, replay and add a late event.
8. Validate each candidate with Great Expectations, quarantine bad rows with reasons, and promote only a clean recheck.
9. Publish eight Gold, BI and AI products as a release, survive an injected failure, and switch the release pointer only on success.
10. Reconcile the BI totals and check that AI features use only data available before the cutoff.

## Notebooks and notes

| Day | Executed notebook | Lab notes | Reflection |
|---|---|---|---|
| 1 | [day01/STUDENT.ipynb](day01/STUDENT.ipynb) | [Lab 01](student/day01/LAB01_NOTES.md) · [Lab 02](student/day01/LAB02_NOTES.md) | [Day 1](student/day01/REFLECTION.md) |
| 2 | [day02/STUDENT.ipynb](day02/STUDENT.ipynb) | [Lab 03](student/day02/LAB03_NOTES.md) | [Day 2](student/day02/REFLECTION.md) |
| 3 | [day03/STUDENT.ipynb](day03/STUDENT.ipynb) | [Lab 04](student/day03/LAB04_NOTES.md) | [Day 3](student/day03/REFLECTION.md) |
| 4 | [day04/STUDENT.ipynb](day04/STUDENT.ipynb) | [Lab 05](student/day04/LAB05_NOTES.md) · [Lab 06](student/day04/LAB06_NOTES.md) | [Day 4](student/day04/REFLECTION.md) |
| 5 | [day05/STUDENT.ipynb](day05/STUDENT.ipynb) | [Lab 07](student/day05/LAB07_NOTES.md) · [Lab 08](student/day05/LAB08_NOTES.md) | [Day 5](student/day05/REFLECTION.md) |

Project documents: [PROJECT_README](student/PROJECT_README.md) · [DECISIONS](student/DECISIONS.md) · [BENCHMARKS](student/BENCHMARKS.md) · [GOVERNANCE](student/GOVERNANCE.md) · [RUBRIC_COMPLIANCE](student/RUBRIC_COMPLIANCE.md)

## Repository structure

```text
masar-ai-data-engineering-ksu/
├── README.md                  ← this page
├── day01/ … day05/            ← course material + our executed STUDENT.ipynb for each day
├── student/                   ← our work
│   ├── PROJECT_README.md      ← full project write-up
│   ├── RUBRIC_COMPLIANCE.md   ← each rubric item → its evidence
│   ├── DECISIONS.md · BENCHMARKS.md · GOVERNANCE.md
│   ├── day01/ … day05/        ← lab notes and daily reflections
│   ├── results/day01/ … day05/← small reports and CSV exports saved from each day
│   ├── charts/                ← the charts on this page (light and dark)
│   └── scripts/make_charts.py ← redraws the charts from results/
├── data/masar-small-v1/       ← fixed synthetic source data (unchanged)
├── src/masar/ · scripts/      ← course pipeline code used by the notebooks
└── docs/COURSE_OVERVIEW.md    ← the instructor's course introduction
```

## How to run

1. Open a day's notebook in Google Colab (Python 3.12 runtime) and run the setup cell.
2. Allow the Drive mount. From Day 2 on, the notebook restores the previous day's `dayNN_handoff.zip` from `MyDrive/Masar_Project` into a separate workspace.
3. Run the cells in order, then run the save cell to export the reports and the next handoff archive.

To redraw the charts on this page from the saved results:

```bash
pip install matplotlib
python student/scripts/make_charts.py
```

Environment: Colab runtime 2026.07, Python 3.12.13, OpenJDK 17, PySpark 3.5.8, delta-spark 3.3.3, dbt-core 1.9.8, dbt-spark 1.9.1, Great Expectations 1.7.0, Kafka 4.0.2 (local broker).

## Limitations

- The dataset is tiny and synthetic. One writer, one Kafka broker and one Spark session were used, so we make no claims about production scale, concurrency or failover.
- Delta was slower than CSV on 72 rows. The benchmark proves equal results, not a speed ranking.
- Costs are hypothetical teaching units, not cloud prices.
- No model was trained and no accuracy is claimed. The AI labels are unobserved, not zero.
- Role-based access and retention periods are documented design decisions, not enforced controls. Power BI was not connected.

## Course credit

Developed as part of **Modern Data Engineering for AI Systems (SDA-DSC-214)**, using course materials by **Meaad Al-Marri**. SDAIA Academy: https://github.com/SDAIAAcademy. #SDAIAAcademy

Based on [the course repository](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu) and [the original Masar repository](https://github.com/almiyead-rgb/masar-modern-data-engineering). The course introduction is kept in [docs/COURSE_OVERVIEW.md](docs/COURSE_OVERVIEW.md).
