# Day 4 — Lab 06 evidence notes

## Identity

- Lab: 06, data quality gate with Great Expectations, quarantine and promotion
- Run date: 2026-12-02
- Code commit: not recorded in this workspace
- Environment: Google Colab runtime 2026.07, Spark 3.5.8, Great Expectations 1.7.0
- Dataset manifest SHA-256: `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

[`day04/STUDENT.ipynb`](../../day04/STUDENT.ipynb): Lab 06 quality (run `cb975f1d3e3445fc96574d1eac68ee51`), rule version `MASAR_QUALITY_V1`, on the corrected Silver table from Day 3. GX checkpoints ran for three cases: trusted, mixed and rechecked. Nothing was skipped.

## Evidence and interpretation

Reports: [quality summary](../results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json), [mixed-candidate policy and quarantine rows](../results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/mixed_policy.json), [GX checkpoint result](../results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/gx_mixed/checkpoint_result.json) and [expectation suite](../results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/gx_mixed/gx/expectations/masar_silver_quality_v1.json).

- Grain: one row per `trip_id`.
- Mixed candidate: 82 rows. GX failed it (12 of 25 expectations passed, 48%), and the batch was blocked for `VOLUME_MISMATCH` and `ROW_RULE_FAILURE`, so `promote_allowed` was false.
- 7 rows were quarantined, one for each reason: `MISSING_TRIP_ID`, `UNKNOWN_DRIVER`, `INVALID_CITY`, `INVALID_TIMESTAMP`, `INVALID_DURATION`, `INVALID_DISTANCE` and `INVALID_FARE` (rejection rate about 8.5%).
- The remaining 75 rows were rechecked as a new candidate and passed GX, as did the trusted table (75 rows). The approved table has the same business digest as Day 3's trusted Silver (`1321d375…`), total SAR 1880.60.
- City distribution: 25 trips each for Riyadh, Jeddah and Dammam in both baseline and current, a distance of 0.0 against a 0.1 threshold (PASS). The report notes this is a fixture-relative diagnostic, not statistical drift.
- Freshness: delivery age 240 s within a 300 s limit, source event age 33,540 s within 43,200 s (both PASS, scenario time `2026-06-04T03:04:00Z`).
- All nine quality checks passed, including `failed_candidate_not_promoted`, `quarantine_delta_readback` and `source_silver_untouched`.

This shows that a failing batch is stopped as a whole, that bad rows are kept with their reasons instead of being dropped silently, and that only a clean recheck is promoted. The report lists what it does not prove: production-scale performance, permission enforcement and legal compliance.

## Rerun and recovery

| GX case | Rows | Result |
|---|---|---|
| trusted | 75 | pass |
| mixed | 82 | fail (13 of 25 expectations failed) |
| rechecked | 75 | pass |

The trusted and rechecked cases hold the same 75 rows and business content. Rechecking is a new validation run on a new candidate, not a change to the failed one, and the source Silver table stayed untouched.

## Decision and next step

Decision: validate every candidate before promotion, reject the whole batch on any blocker, quarantine invalid rows with reason codes, and promote only a new candidate that passes. Limitation: the rules and thresholds are tuned to this small synthetic fixture, and access to the quarantine table is not enforced. Next step: Day 5 serves only the approved table to AI/BI consumers.

## Daily question

See [REFLECTION.md](REFLECTION.md).
