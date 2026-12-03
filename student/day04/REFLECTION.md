# Day 4 reflection

## Question

A candidate contains 82 rows and fails validation because seven rows are invalid. What must happen before the remaining 75 rows can be approved?

## My first answer

Reject the full candidate, quarantine the 7 invalid rows with their validation rules, and approve only the remaining 75 valid rows in a new clean candidate.

## Evidence from my run

We observed 82 candidate rows, 7 quarantined rows, and 75 approved rows with a total fare of 1880.60 SAR as recorded in our metrics.

## What I corrected after discussion

My first answer is right in outcome, but one step should be explicit: the remaining 75 rows form a new candidate that must pass its own quality validation before it is approved. In my run that recheck passed GX with 75 rows (`trusted_and_rechecked_pass_gx: true` in the Day 4 quality report).
