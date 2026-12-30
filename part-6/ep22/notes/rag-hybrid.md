---
title: Hybrid search
topic: course
updated: 2026-11-10
---
## RRF
Reciprocal rank fusion (RRF) gives each document 1 / (k + rank) from each list and adds them up. It fuses ranks, not raw scores.

## Choosing k
The RRF paper fixed k = 60 in a pilot and found the choice was not critical.
