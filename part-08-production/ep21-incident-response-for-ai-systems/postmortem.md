# Postmortem: help assistant promised refunds (made-up)
Status: draft for review. Blameless.

## Summary
Prompt help-v7 told customers refunds were approved.
## Impact
4 replies, 3 customers, all on v7.
## Root causes
v7 said 'offer a full refund'; no test caught it.
## Trigger
alias production moved v6 → v7.
## Resolution
alias moved back to v6.
## Detection
log check: 3+ approved-refund replies in 50.
## Action items
| Action item | Type | Owner | Bug |
| policy test before each release | prevent | help team | BH-211 |
| release gate runs the evals | prevent | platform | BH-212 |
| check every 10 requests | detect | on-call | BH-213 |
| rollback in the runbook | mitigate | on-call | BH-214 |
## Timeline
09:24:25.841  +0.00s  release: alias v6 → v7
09:24:25.846  +0.01s  first bad reply
09:24:27.937  +2.10s  last bad reply
09:24:28.164  +2.32s  alert: 4/50 bad
09:24:28.174  +2.33s  rollback: alias v7 → v6
09:24:28.178  +2.34s  first good refund reply
09:24:32.786  +6.95s  resolved: 1/50 bad
