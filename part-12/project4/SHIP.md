# Ship checklist — small router (project 4)

Checked 2026-12-26 on made-up data, one Mac. Ticked items have evidence in `results/` or a check that ran.
Education, not legal advice.

## Evaluate
- [x] New held-out set in new styles, scored before any change (`results/eval.json`, v1: 37/42, 9 fell back)
- [x] One attempt, before/after on the new set (v2: 40/42, still 9 fell back)
- [x] Head-to-head with large-only on test, hard and new (stub example replies, so a stand-in)
- [x] Release gate exits 1 on any missed target (`python -m distil.gate`); first run BLOCKED
- [x] Target change written down with its reason (CHANGELOG.md, targets v2); v1 still blocked under it
- [ ] Fresh messages for the next claim: the new set has now informed a release decision
- [ ] Re-run everything with the real large model (needs a key and a budget; not done in this course)

## Monitor
- [x] Drift rule with an alert (`plan/drift.yaml`); fires on the new set (21% low confidence)
- [x] Logs keep a text hash, label, confidence and path, never the text (Part 11 #7)
- [ ] A named person who gets the alert and reviews a daily sample

## Cost and speed
- [x] Monthly cost at the measured fallback, made-up prices (USD 190.07 vs USD 376.49 large-only)
- [x] p50/p95 for both paths, local, one machine (`results/eval.json`)
- [ ] Latency on the real host with the real large model (here the fallback path ends at a local stub)

## Safety, data, licences
- [x] Risks R1–R6 run (`distil/risks.py`); large model down → human queue
- [x] Model card with data, limits and licences (MODEL_CARD.md; licences by reference to Part 11 #11)
- [ ] Read the provider's terms on training with its outputs (risk R3; not summarised here)

## Package and release
- [x] README, `run.sh`, `requirements.txt`, `.env.example` with a placeholder key
- [x] Dockerfile (text only; no image built or pulled)
- [x] Rollout plan: shadow → 10% canary → full; rollback = `ROUTER_MODE=large_only` (ROLLOUT.md), drilled
- [ ] Shadow week and canary week on live traffic
