# Day 3 — Lab 04 evidence notes

## Identity

- Lab: 04, Delta transactions, approved revisions and safe maintenance
- Run date: 2026-12-02
- Code commit: not recorded in this workspace
- Environment: Google Colab runtime 2026.07, Python 3.12.13, Spark 3.5.8, Delta Lake 3.3.3
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day03/STUDENT.ipynb`](../../day03/STUDENT.ipynb): Lab 04a transactions and approved revisions (run `5d562fe140e340f6b1609de54f922b75`) and Lab 04b safe maintenance and recovery (run `98633ce24144466481a6bfa02532b417`), on workspace `outputs/day01_bronze_4iazftyx`, restored from the Day 2 handoff. Nothing was skipped.

## Evidence and interpretation

Reports: [transactions](../results/day03/day01_bronze_4iazftyx/reports/day03_transactions.json), [maintenance](../results/day03/day01_bronze_4iazftyx/reports/day03_maintenance_latest.json) and [metrics](../results/day03/day03_metrics.json).

- Correction: Silver went from version 1 to version 2 with the approved revision. Rows stayed at 75 (one row per `trip_id`), trip `SYN_T0001` now reads SAR 23.00, and the total is SAR 1880.60, matching the expected SAR 1,880.60.
- All six transaction checks passed, including `same_revision_conflict_rejected`, `mixed_valid_invalid_batch_rejected_atomically` and `actual_prior_version_read` (version 1 was read back).
- Intentional rejection: a write that broke a CHECK constraint failed with `DeltaInvariantViolationException`, and the committed table stayed at version 2 with the same digest.
- All seven maintenance checks passed. On isolated copies, an unexpected column was rejected (`AnalysisException`, schema mismatch, table unchanged), an approved schema evolution kept all 75 business rows, OPTIMIZE compacted 4 files (28,486 bytes) into 1 (12,739 bytes) with the same values, and a DELETE (75 → 74 rows) was undone by RESTORE as a new commit (back to 75 rows and the original digest).
- VACUUM was a dry run only: retention 168 hours, 0 files deleted. The trusted Silver table stayed at version 4 with 75 rows.

This shows a revision-aware correction is applied once, and that rejected writes and maintenance on copies leave the trusted table unchanged for this fixed dataset. The reports list what it does not prove: concurrent writers, multi-table ACID, crash durability, cloud deployment, real expired-file deletion by VACUUM, and any performance gain from compaction.

## Rerun and recovery

| Silver step | Delta version | Rows | Business digest (start) |
|---|---|---|---|
| before correction | 1 | 75 | `0d16e279…` |
| after correction | 2 | 75 | `1321d375…` |
| after replay of the same revision | 3 | 75 | `1321d375…` |
| after stale (older) revision | 4 | 75 | `1321d375…` |

Versions 2–4 share one business digest. A replay or a stale delivery adds a new commit but does not change any business value, so the fare stays SAR 23.00 instead of being added to again. On the recovery copy, RESTORE returned the original digest after the DELETE.

## Decision and next step

Decision: apply corrections only through a revision-aware MERGE keyed on `trip_id`, accept a newer approved revision, treat an identical replay as a no-op, ignore stale revisions, and stop on a same-revision conflict. Run schema changes, compaction, deletes and restores on isolated copies, and keep VACUUM as a dry run with the retention threshold. Limitation: these checks ran with a single writer on a small local table, so concurrency and production-scale behaviour are untested. Next step: Day 4 streaming and data-quality checks on the corrected Silver table.

## Daily question

See [REFLECTION.md](REFLECTION.md).
