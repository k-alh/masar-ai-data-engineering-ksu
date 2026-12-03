# Benchmark evidence

## Measurement contract

- Input: 72 trip rows, read from the source CSV and from Delta version 0
- Environment: Google Colab, local Spark 3.5.8, delta-spark 3.3.3, Python 3.12.13, Java 17
- Query: row count, non-null fare count and fare total, collected to the driver
- Repeats: 1 warm-up and 4 measured runs per format, in alternating order
- Caching: no explicit Spark cache; OS, JVM and metadata caches not controlled
- Timed: query construction, planning, action and collect. Not timed: session startup and ingestion
- Equal-result test: both returned 72 rows, 72 non-null fares, total 1794.60, with matching payload hashes
- Query plans: [CSV](results/day01/day01_bronze_4iazftyx/reports/plans/csv.txt) and [Delta v0](results/day01/day01_bronze_4iazftyx/reports/plans/delta_v0.txt)

## Observed values

Measured seconds on 2026-11-30 ([benchmark.json](results/day01/day01_bronze_4iazftyx/reports/benchmark.json)):

| Format | Run 1 | Run 2 | Run 3 | Run 4 | Median | Min | Max |
|---|---|---|---|---|---|---|---|
| CSV | 0.393 | 0.231 | 0.253 | 0.208 | 0.242 | 0.208 | 0.393 |
| Delta v0 | 2.882 | 2.510 | 1.506 | 1.442 | 2.008 | 1.442 | 2.882 |

Delta's median was about 8.3 times the CSV median in this run.

Hypothetical cost assumptions, kept separate from measurements ([cost_model_result.json](results/day01/day01_bronze_4iazftyx/reports/cost_model_result.json)): 30 days, 4 cores, 0.50 TU per core-hour, 2 work hours plus 0.25 startup hours per day, 100 GiB at 0.20 TU per GiB-month, and 30 TU monthly extra for scheduling.

| Scenario | Compute hours | Total TU per month |
|---|---|---|
| Always-on | 720 | 1460 |
| Scheduled | 67.5 | 185 |

## Limits

A 72-row local scan cannot establish cloud cost, production scalability or a guaranteed speed-up. The cost model excludes provider prices, tax, egress, request fees, latency targets and production sizing.
