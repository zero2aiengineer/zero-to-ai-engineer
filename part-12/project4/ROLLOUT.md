# Rollout and rollback plan (small router v2)

Made-up shop and numbers; education, not legal advice. Canary = "a partial and time-limited deployment of a change
in a service and its evaluation" (Google SRE Workbook, ch. 16, "Canarying Releases").

## Stages
1. **Shadow, 1 week.** The large model still answers every message; v2 runs beside it and only logs its label and
   confidence (text hash, never text). Watch: agreement with the large model, low-confidence share.
2. **Canary, 10% of messages, 1 week.** v2 + fallback answers 10%; the rest stay large-only (the control).
3. **Full, 100%.** Only if the canary meets every target below on its own traffic.

## Targets on live traffic (strict; thousands of messages a day make the interval narrow)
- fallback (low-confidence) share ≤ 0.20 for every day (the cap from `plan/metrics.yaml`)
- disagreement with the large model on answered messages ≤ 0.05 in a daily sample checked by a person
- p95 of the small path ≤ 50 ms; 0 invalid labels; human-queue share not rising
- monthly cost at the measured fallback ≤ 0.5 of large-only (made-up prices; check the provider's pricing page)

## Rollback: back to large-only
Trigger: any target missed for a day, a drift alert (`plan/drift.yaml`) that a person cannot explain, or a
complaint about mis-routing that the logs confirm.
1. Set `ROUTER_MODE=large_only` and restart the service (same image, same models; no retraining).
2. Check `GET /health` shows `"mode": "large_only"` and new log lines show `routed_by: large`.
3. Drill (episode 12, local stub): new set 39/42, 42 of 42 answered by the large model (`results/eval.json`).
4. Keep v1 and v2 files (`models/v1/`, `models/v2/`) so a known router can be restored after a fix.
5. Write what happened in CHANGELOG.md; label the messages that caused it; retrain only after the gate passes.
