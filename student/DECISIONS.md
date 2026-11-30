# Architecture decision log

## Decision

Use a small lakehouse with Delta tables in Bronze, Silver and Gold layers, processed by Spark on a scheduled basis. Context: synthetic transport feeds that can be redelivered and later feed reporting and AI outputs. Alternatives considered: a warehouse built around governed analytical tables, and a data lake of plain files.

## Reason and evidence

- The raw history must survive redelivery: Bronze held 144 trip receipts for 72 trips, and version 0 still returned 72 rows ([bronze.json](results/day01/day01_bronze_4iazftyx/reports/bronze.json)).
- Scheduled operation costs 185 TU against 1460 TU always-on under the assumption of 2 work hours per day ([cost_model_result.json](results/day01/day01_bronze_4iazftyx/reports/cost_model_result.json)). TU are hypothetical.
- Speed is not the reason: Delta was slower than CSV on the small scan ([BENCHMARKS.md](BENCHMARKS.md)).

## Consequences

- Complexity: Spark, Delta logs and layer rules are more to operate than plain files.
- Cost: the estimate depends on the assumed hours, prices and the scheduling overhead.
- Reliability: each table commits separately, and the repeated-batch guard assumes a single writer.
- Privacy: only synthetic data is used and the repository is public. Access and retention controls have not been implemented.
- Would change if: work exceeded 23.25 hours per day (favouring always-on), only governed SQL reporting were needed (a warehouse may be simpler), or consumers needed faster results than a schedule provides.
