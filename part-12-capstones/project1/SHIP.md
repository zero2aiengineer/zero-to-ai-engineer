# Ship checklist (capstone 1, support assistant)

Ticked = done and checked by a script in this repo. Data, replies and prices are made up.

- [x] Plan: problem, users, metrics with targets, eval set, risks, budget (`plan/`, episode 1)
- [x] Eval set answers checked in their source pages by script (`support.plan.verify`)
- [x] Fresh held-out set, written after the build, scored through `POST /ask` (`results/heldout.json`)
- [x] Faithfulness: every number and code in each answer is in the cited page
- [x] Citation accuracy and refusals meet targets
- [x] Red-team set through the API, pass/fail per case, logs checked for personal data (`results/redteam.json`)
- [x] Load test: p50/p95 at 1, 8 and 32 at a time, local, one machine (`results/load.json`)
- [x] Cost per 1,000 questions from token estimates, made-up prices (`results/heldout.json`)
- [x] Release gate passes every target in `plan/metrics.yaml` (`python -m support.gate`)
- [x] Every change to a threshold or target recorded with its reason (`CHANGELOG.md`)
- [x] Structured JSON logs, personal data redacted before writing (`support/api.py`)
- [x] No key in code or image: `.env.example` has a placeholder; `.env` is git-ignored
- [x] `Dockerfile` (text, not built), `requirements.txt` pinned, `run.sh`, README run instructions
- [ ] Re-run the whole suite with the real model before real users (needs a key and a budget; not done in this course)
- [ ] Fresh questions for the next round: the threshold was changed after seeing the held-out misses
- [ ] Known miss h14 (retrieval): fix and re-test
- [ ] Load test on the real host, with real model latency (here: one laptop, made-up stub delay)
- [ ] Named owner for alerts, a rollback plan, and a review of logged hand-offs each week
