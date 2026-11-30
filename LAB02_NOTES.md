# Day 1 — Lab 02 evidence notes

[Course home](https://github.com/almiyead-rgb/masar-ai-data-engineering-ksu)

## Identity

- Lab: 02, cost and local scan evidence
- Run date: 2026-11-30
- Code: `almiyead-rgb/masar-ai-data-engineering-ksu`, main branch. The run output did not print the commit; `e5d3d6977e9ae159b2df23e6d41625fd1029131f` was the branch head when these notes were written.
- Environment: Google Colab, Python 3.12.13, OpenJDK 17.0.19, Spark 3.5.8, delta-spark 3.3.3
- Dataset: MASAR_SMALL_V1, manifest SHA-256 `20a7e45bed2980b9394c10e8532da3b9f40f614366bb2df26a88610253e768e3`

## What ran

The Lab 02 cell of [`day01/STUDENT.ipynb`](../../day01/STUDENT.ipynb): the cost model and a Spark scan benchmark on the Lab 01 workspace. The saved outputs show no errors.

## Evidence and interpretation

Evidence: [cost_model_result.json](../results/day01/day01_bronze_4iazftyx/reports/cost_model_result.json) and [benchmark.json](../results/day01/day01_bronze_4iazftyx/reports/benchmark.json).

- Cost model (hypothetical teaching units, TU): always-on 1460, scheduled 185, difference 1275. These are arithmetic results of stated assumptions, not prices.
- Scan: CSV and Delta version 0 returned the same 72 rows and fare total 1794.60. Median time was 0.242 s for CSV and 2.008 s for Delta.
- Grain: one row per trip in the 72-row population; the query returns one aggregate result.
- This shows both reads give equal results and that CSV was faster in this run. It does not show cloud cost, production scale or a general ranking of the formats.

## Rerun and recovery

One warm-up and four measured repetitions per format, alternating which ran first. Result content matched (identical payload hashes), while timings varied: CSV 0.208–0.393 s, Delta 1.442–2.882 s. A second full notebook run was not recorded.

## Decision and next step

Decision: for the modelled workload of 2 work hours per day, scheduled operation is preferred. It stops being cheaper beyond 23.25 work hours per day (at 23.75 hours it costs 1490 TU against 1460). Limitation: the sample is tiny and OS, JVM and metadata caches were not controlled. Next step: continue to Silver with Delta for its table history, not for a speed claim.

## Daily question

See [REFLECTION.md](REFLECTION.md).
