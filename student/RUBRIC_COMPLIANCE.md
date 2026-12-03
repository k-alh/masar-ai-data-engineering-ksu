# Rubric compliance matrix

Each row of the [course rubric](../assessment/RUBRIC.md) mapped to where our evidence is. All results come from our own Colab runs (workspace `outputs/day01_bronze_4iazftyx`) on the synthetic `MASAR_SMALL_V1` dataset. Points are left for the reviewer.

[← Back to the project front page](../README.md) · [Full write-up](PROJECT_README.md)

## 1. Business problem, architecture and cost (10)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Explain the problem | 2 | Redelivery, late trips and corrections make reports disagree; 144 receipts vs 72 trips | [PROJECT_README › Business problem](PROJECT_README.md#business-problem) |
| Compare architectures | 3 | Lakehouse vs warehouse vs plain data lake, with reasons and when we would change | [DECISIONS.md](DECISIONS.md) |
| Compute/storage and cost | 3 | Always-on 1,460 TU vs scheduled 185 TU; break-even 23.25 h/day; CSV vs Delta scan | [cost_model_result.json](results/day01/day01_bronze_4iazftyx/reports/cost_model_result.json), [BENCHMARKS.md](BENCHMARKS.md), [Lab 02 notes](day01/LAB02_NOTES.md) |
| Show the architecture | 2 | Mermaid diagram and tool roles | [Front page › Architecture](../README.md#architecture) |

## 2. Bronze, ELT, Silver and dbt (20)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Raw/source evidence | 5 | Source inspection, 144 receipts in two batches with equal payload digest, version 0 readback | [source_inspection.json](results/day01/day01_bronze_4iazftyx/reports/source_inspection.json), [bronze.json](results/day01/day01_bronze_4iazftyx/reports/bronze.json), [Lab 01 notes](day01/LAB01_NOTES.md) |
| Types and relationships | 5 | Typed staging matches the source oracle; drivers unique and join-safe; GPS valid | [day02_staging_latest.json](results/day02/day01_bronze_4iazftyx/reports/day02_staging_latest.json), [Lab 03 notes](day02/LAB03_NOTES.md) |
| Duplicates and late arrivals | 5 | Five scenarios: receipts 144 → 150, Silver 72 → 75, replays leave the business digest unchanged | [day02_silver.json](results/day02/day01_bronze_4iazftyx/reports/day02_silver.json) |
| Actual dbt models and tests | 5 | `PASSED_DBT_NATIVE`; phases 72 / 72 / 75 / 75 rows; models and tests in `day02/dbt/` | [dbt_attempt.json](results/day02/dbt_validation_a1ig_n38/reports/dbt_attempt.json), [dbt run results](results/day02/dbt_validation_a1ig_n38/dbt/commands/) |

## 3. Delta reliability and corrections (15)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Real Delta transactions | 3 | Silver versions 1 → 4 with commits and digests | [day03_transactions.json](results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json) |
| Rejected write evidence | 4 | CHECK violation (`DeltaInvariantViolationException`), same-revision conflict and mixed valid/invalid batch rejected; table unchanged | [day03_transactions.json](results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json), [Lab 04 notes](day03/LAB04_NOTES.md) |
| Revision-aware correction/replay | 4 | SYN_T0001 SAR 18.00 → 23.00 once; replay and stale revision do not change it | [day03_metrics.json](results/day03/day03_metrics.json), [Day 3 reflection](day03/REFLECTION.md) |
| History and recovery | 4 | Prior version read back; schema evolution, OPTIMIZE 4 → 1 files, DELETE undone by RESTORE, VACUUM dry run | [day03_maintenance_latest.json](results/day03/day01_bronze_4iazftyx/reports/day03_maintenance_latest.json) |

## 4. Event ingestion (10)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Kafka producer/consumer | 4 | Local Kafka broker; producer and consumer reports per phase; offsets reconcile | [day04_stream_latest.json](results/day04/day01_bronze_4iazftyx/reports/day04_stream_latest.json), [per-phase reports](results/day04/day01_bronze_4iazftyx/reports/day04/150915cbff564d85b42a9bd86df00a45/) |
| Checkpoint restart | 3 | Same checkpoint and query ID across four phases, new run ID each time, no re-read on restart | [Lab 05 notes](day04/LAB05_NOTES.md) |
| Delivery, identity and lateness | 3 | 219 messages vs 217 unique events; replay keeps the event digest; one late event added | [Lab 05 notes](day04/LAB05_NOTES.md), [day04_metrics.json](results/day04/day04_metrics.json) |

## 5. Quality, observability and governance (15)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| GX quality gate | 5 | GX 1.7.0 checkpoints: trusted pass, mixed fail (13 of 25 expectations failed), rechecked pass | [day04_quality_latest.json](results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json), [mixed checkpoint result](results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/gx_mixed/checkpoint_result.json) |
| Quarantine and revalidation | 4 | 7 rows quarantined, one per reason code; batch blocked; 75 rows promoted only after a new candidate passed | [mixed_policy.json](results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/mixed_policy.json), [Day 4 reflection](day04/REFLECTION.md) |
| Operational observations | 3 | Freshness (240 s of a 300 s limit), city distribution check, stream batch progress and durations | [Lab 06 notes](day04/LAB06_NOTES.md), [day04_stream_latest.json](results/day04/day01_bronze_4iazftyx/reports/day04_stream_latest.json) |
| Ownership, lineage, access, retention | 3 | Steward role, lineage table per layer, intended access, retention and erasure procedure | [GOVERNANCE.md](GOVERNANCE.md) |

## 6. Gold, AI and BI consumers (15)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Product contracts and grain | 4 | Eight products, each with rows and grain; all schema and key checks pass | [Lab 07 notes](day05/LAB07_NOTES.md), [day05_serving_latest.json](results/day05/day01_bronze_4iazftyx/reports/day05_serving_latest.json) |
| BI reconciliation | 4 | 75 trips and SAR 1,880.60 by zone match Silver and Gold totals | [bi_fact_trips.csv](results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/bi_fact_trips.csv), [Lab 08 notes](day05/LAB08_NOTES.md) |
| Time-aware AI inputs | 5 | Features use only data before the `03:05Z` cutoff (latest source time `03:00Z`); the target is not an input | [ai_zone_hourly_features.csv](results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/ai_zone_hourly_features.csv), [Lab 08 notes](day05/LAB08_NOTES.md) |
| Unknown versus zero | 2 | All three labels `NULL` with status `UNOBSERVED`, written as empty CSV fields, not 0 | [ai_zone_hourly_labels.csv](results/day05/day01_bronze_4iazftyx/reports/serving/d13b0b73be5b4961b074bf04f8fe41be/ai_zone_hourly_labels.csv) |

## 7. Integration, reproducibility and documentation (10)

| Sub-item | Pts | What we show | Evidence |
|---|---:|---|---|
| Dependency order | 4 | Each day restored the previous day's handoff into a separate workspace before running | Setup-cell outputs in the [Day 2](../day02/STUDENT.ipynb)–[Day 5](../day05/STUDENT.ipynb) notebooks |
| State save/restore | 2 | Daily handoff ZIPs on Drive with SHA-256 printed by each save cell | Save-cell outputs in all five notebooks |
| Failed-candidate recovery | 2 | Injected failure after one table; previous release kept; rebuild has a new ID and equal content hashes | [day05_recovery.json](results/day05/day01_bronze_4iazftyx/reports/day05_recovery.json), [failed candidate](results/day05/day01_bronze_4iazftyx/reports/day05_failures/8454c05381da4da2974b295f67b347f5.json) |
| README and final version | 2 | Front page, full write-up, run order, limitations, course credit | [Front page](../README.md), [PROJECT_README.md](PROJECT_README.md) |

## 8. Five daily evidence-based answers (5)

| Day | Pts | Evidence |
|---|---:|---|
| 1 | 1 | [Reflection](day01/REFLECTION.md): 72 business trips from 144 receipts |
| 2 | 1 | [Reflection](day02/REFLECTION.md): Silver stays at 75 on redelivery, keyed on `trip_id` |
| 3 | 1 | [Reflection](day03/REFLECTION.md): the fare stays SAR 23, not 28, on replay |
| 4 | 1 | [Reflection](day04/REFLECTION.md): reject, quarantine 7, revalidate 75 (with our correction) |
| 5 | 1 | [Reflection](day05/REFLECTION.md): 75 vs 3 rows is a grain difference, not lost trips |
