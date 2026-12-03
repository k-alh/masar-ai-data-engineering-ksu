# Day 4 reflection

## Question

A candidate contains 82 rows and fails validation because seven rows are invalid. What must happen before the remaining 75 rows can be approved?

## My first answer

Reject the full candidate, quarantine the 7 invalid rows with their validation rules, and approve only the remaining 75 valid rows in a new clean candidate.

## Evidence from my run

We observed 82 candidate rows, 7 quarantined rows, and 75 approved rows with a total fare of 1880.60 SAR as recorded in our metrics.

Evidence files: [day04_metrics.json](../results/day04/day04_metrics.json) (`candidate_rows: 82`, `quarantined_rows: 7`, `approved_rows: 75`), [day04_quality_latest.json](../results/day04/day01_bronze_4iazftyx/reports/day04_quality_latest.json) and the [quarantine policy with reason codes](../results/day04/day01_bronze_4iazftyx/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51/mixed_policy.json).

## What I corrected after discussion

My first answer is right in outcome, but one step should be explicit: the remaining 75 rows form a new candidate that must pass its own quality validation before it is approved. In my run that recheck passed GX with 75 rows (`trusted_and_rechecked_pass_gx: true` in the Day 4 quality report).
