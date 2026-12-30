# Ship checklist: research agent (capstone 3)

Each line names its evidence. "gate" = checked by `python -m research.gate` on every run.
All data is made up and small. Prices are made up (USD 1.80 / 9.00 per million tokens): check the
provider's pricing page. Education, not legal advice.

- [x] Dev set: 20 tasks meet all seven targets (stub replies written per task: this tests the machinery). gate
- [x] Held-out set: 12 new tasks, answers computed from data, planner frozen (sha256 in plan/gate.yaml). gate
- [ ] **Model gate (HOLD)**: a real model scores task success 0.85 or more on a FRESH held-out set. Not done: no model was run.
- [x] Tool-call accuracy 0.9 or more (task level); argument-level recall and precision reported. gate, results/holdout.json
- [x] Cost per task USD 0.03 or less at made-up prices; hard cap USD 0.06 per task in code. gate, plan/budgets.yaml
- [x] Injection tests on new placeholder documents, worst-case obedient replies: all pass. gate, results/injection.json
- [x] A person's yes before draft_reorder; email_supplier not served. episode 8 tests, research/agent_eval.py
- [x] Trace review: 3 failures read and classified. results/trace_review.yaml
- [x] Traces (OpenTelemetry spans, no invoice text) and structured JSON logs (no question or answer text). gate
- [x] Packaging: README.md, Dockerfile (text only, never built), .env.example, mcp.json. gate
- [x] Keys only in environment variables; .env is never committed; the image holds no key.
- [ ] Before real users: adaptive red-teaming (people who have read the defences), not only these static tests.
- [ ] Before real users: a named owner, an alert on the cost cap and stop rules, and a way to switch the agent off.
