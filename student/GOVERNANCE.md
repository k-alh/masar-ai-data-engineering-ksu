# Governance evidence

## Dataset and ownership

- Dataset: `MASAR_SMALL_V1`, a synthetic transport dataset (trips, drivers and GPS events with `SYN_` identifiers). Manifest SHA-256 `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`.
- Source path: `data/masar-small-v1` in the course repository, kept frozen so every run uses the same inputs.
- Steward role: the course project owner (the learner running the labs) for this training workspace.
- Permitted use: training and course exercises only. The data contains no real people, and these notes contain no real personal contact details.

## Lineage and access

| Layer | Inputs | Transformation | Output | Intended access |
|---|---|---|---|---|
| Bronze (Day 1) | `trips.csv`, drivers, GPS JSON | Append-only ingest with batch ID and source hash | `mini_lakehouse/bronze/*` | Engineers only; keeps raw identifiers and every delivery |
| Bronze stream (Day 4) | Kafka topic | Structured Streaming with checkpoint | `mini_lakehouse/bronze/gps_stream/…` | Engineers only |
| Silver (Days 2–3) | Bronze trips | One row per `trip_id`, revision-aware MERGE | `mini_lakehouse/silver/trips` | Engineers and analysts |
| Quality (Day 4) | Silver candidate | GX checkpoint and rule policy `MASAR_QUALITY_V1` | approved table and `mini_lakehouse/quarantine/day04/…` | Approved table for analysts; quarantine for data stewards only |
| Gold/BI (Day 5) | Approved Silver | Aggregates | BI outputs | BI consumers, with aggregates instead of raw driver or trip identifiers |

Raw identifiers (trip, driver and event IDs, GPS coordinates) stay in Bronze and Silver. BI outputs are meant to use aggregates such as city and day totals. These access levels are design decisions; permission enforcement was not tested.

## Quality and retention

- Quality evidence: the [quality summary](results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json) and the [quarantine policy with reason codes](results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/mixed_policy.json). 7 of 82 candidate rows were quarantined and the failed batch was not promoted.
- Retention: the daily handoff ZIPs on Drive and the Delta history are kept for the length of the course to allow recovery and review. Day 3 showed VACUUM only as a dry run with the 168-hour retention threshold, so old files were not deleted.
- Erasure procedure for training: deleting a record means removing it from Bronze, Silver and quarantine and then vacuuming past the retention window. Older handoff ZIPs and Delta history would still hold it until they are deleted too, so erasure is incomplete while those copies exist.
- This is not legal advice or a compliance certificate.
