---
title: Measuring retrieval
topic: course
updated: 2026-11-20
---
## recall@k
recall@k is the share of the right chunks that appear in the top k results, averaged over the questions.

## MRR
Mean reciprocal rank: 1 / the rank of the first right result, 0 if none is found, averaged over the questions.

## How many test questions
A tiny test set swings a lot: with 10 questions, one question moves recall by 0.1. Add a question each time you find a failure.
