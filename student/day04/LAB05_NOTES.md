# Day 4 — Lab 05 evidence notes

## Identity

- Lab: 05, Kafka GPS stream into Delta with checkpointed Structured Streaming
- Run date: 2026-12-02
- Code commit: not recorded in this workspace
- Environment: Google Colab runtime 2026.07, Spark 3.5.8, local Kafka broker
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day04/STUDENT.ipynb`](../../day04/STUDENT.ipynb): Lab 05 streaming (run `150915cbff564d85b42a9bd86df00a45`, topic `masar-day04-150915cbff564d85b42a9bd86df00a45`) on workspace `outputs/day01_bronze_4iazftyx`, restored from the Day 3 handoff. Kafka and Spark both executed; nothing was skipped.

## Evidence and interpretation

Reports: [streaming summary](../results/day04/day01_bronze_4iazftyx/reports/day04_stream_latest.json), [per-phase consumer and producer files](../results/day04/day01_bronze_4iazftyx/reports/day04/150915cbff564d85b42a9bd86df00a45/) and [metrics](../results/day04/day04_metrics.json).

- Grain: the raw Bronze stream keeps one row per Kafka delivery (transport key); the Silver event table keeps one row per `event_id`.
- Final result: 219 transport receipts and 217 unique GPS events. The two extra receipts are a deliberate replay; the extra event is the late arrival.
- All 13 streaming checks passed, including `producer_consumer_offsets_reconcile`, `transport_keys_always_unique`, `late_event_retained`, `all_events_link_to_trusted_trips` and `unique_events_delta_readback`.

This shows that replayed deliveries are kept in Bronze without creating duplicate events, and that a late event is added, for this fixed dataset. The report lists what it does not prove: crash-recovery stress, broker failover, distributed deployment and watermark execution.

## Rerun and recovery

| Phase | Transport rows | Unique events | Batches | Event digest (start) |
|---|---|---|---|---|
| base | 216 | 216 | 0–2 | `e28fad43…` |
| restart | 216 | 216 | 3 | `e28fad43…` |
| replay | 218 | 216 | 3 | `e28fad43…` |
| late | 219 | 217 | 4 | `9ef81690…` |

All four phases used the same checkpoint (`checkpoints/day04/gps_150915cbff564d85b42a9bd86df00a45`) and the same query id (`c34937f8…`), each with a new run id. The restart resumed from the checkpoint without re-reading data, and the replay added receipts but left the event digest unchanged. Only the late phase changed business content, by adding one event.

## Decision and next step

Decision: keep every Kafka delivery in Bronze for lineage, deduplicate on `event_id` for Silver, and keep one checkpoint per query so a restart continues instead of reprocessing. Limitation: this ran with one local broker and no watermark, so failover and late-data cut-offs are untested. Next step: Lab 06 quality gate before anything is promoted.

## Daily question

See [REFLECTION.md](REFLECTION.md).
