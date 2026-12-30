# Capstone 4: small model replaces large

Bookshop Helper (a made-up UK bookshop) routes every customer message (orders, returns, delivery, stock,
account, other) by calling a large hosted model. This project distils that router into a small local model,
with the large model kept as a fallback for messages the small model is unsure about.

Part 12 of Zero to AI Engineer, episodes 10–12:
1. **Plan**: problem and what must not get worse, targets, data plan, two candidate small
   models with real parameter counts, fallback design, risks, and a measured baseline for the large model.
2. **Build**: train both candidates on the teacher's labels, choose one and its confidence threshold on
   out-of-fold training predictions, score test and hard once, serve it with FastAPI and the large-model fallback.
3. **Evaluate and ship** (this state): a new held-out set in new styles, one attempt to cut the fallback rate (v2),
   drift with an alert rule, cost and latency, a release gate (blocked, then a recorded target change), the six risk
   checks, a model card, a Dockerfile (text only) and a rollout and rollback plan.

## Run

```sh
./run.sh
```

Needs [uv](https://docs.astral.sh/uv/). Step 1 (`python -m distil`, episode 10) builds `teacher/example_replies.jsonl`,
prints the targets, checks the fallback design and the risk links, counts both candidates from the cached weights,
starts the local stub on 127.0.0.1, routes all 222 messages through it, and writes `results/baseline.json` and
`results/teacher_labels.jsonl`. Step 2 (`python -m distil.build`, episode 11) trains A and B on the teacher's labels
(CPU, seed 9), picks the model and the threshold on 5 template folds of the training set, scores test and hard,
saves the router to `models/`, serves it on a free 127.0.0.1 port (low confidence → the anthropic SDK → the local
stub), measures p50/p95 latency, writes `results/build.json`, `results/oof.json` and `results/route_log.jsonl`
(hash of the text, never the text), and stops both servers. Step 3 (`python -m distil.evaluate`, episode 12) scores v1 and the retrained v2 on test, hard and
the new set through the service, checks drift, cost and latency, drills the rollback and runs the risk checks
(`results/eval.json`); then `python -m distil.gate` runs four times (episode 10's targets block v1 and v2; targets v2
still block v1 and pass v2, which `--ship` copies to `models/`). About 4 minutes on one laptop. No real model, no API key, no network:
models load from the local Hugging Face cache (`HF_HUB_OFFLINE=1`). `MODEL` defaults to a placeholder;
for a real deployment pick a current model ID from the provider's models page.

## Layout

- `plan/problem.md`: today, why change (cost, latency, privacy, provider dependence), what must not get worse
- `plan/metrics.yaml`: six targets (accuracy vs the large model, invalid labels, p95 latency, monthly cost, fallback rate)
- `plan/data_plan.md`: de-duplicate, templates, split by template, hard set, teacher labels, spot check
- `plan/system_prompt.txt`: today's routing prompt for the large model
- `plan/teacher_mistakes.yaml`: the 13 hand-written wrong or broken example replies of the stub
- `plan/candidates.yaml`: A = all-MiniLM-L6-v2 + logistic-regression head; B = SmolLM2-135M-Instruct + LoRA
- `plan/fallback.yaml`: confidence threshold, large-model fallback, human queue, logging, alarm
- `plan/cost.yaml`: made-up volume and prices
- `plan/risks.yaml`: six risks, each linked to a check
- `distil/`: data prep, stub, teacher client, token counts, costs, candidate counts, baseline, plan checks
- `results/baseline.json`: the large model's (stub's) accuracy, mistakes, token estimate; `results/teacher_labels.jsonl`: training labels for episode 11
- `distil/students.py` (episode 11): training set from the teacher's labels (invalid replies dropped), A = frozen MiniLM
  + logistic-regression head trained with AdamW, B = SmolLM2-135M-Instruct + LoRA r 8 + head (Part 9 #5's recipe),
  out-of-fold predictions, model choice, threshold table and pick
- `distil/serve.py`: save/load the router, FastAPI `POST /route` and `GET /health`, large-model fallback through the
  anthropic SDK (base URL must be 127.0.0.1 here), human queue if that fails, hashed log
- `distil/build.py`: the episode 11 run; `results/build.json`: loss curves, timings, out-of-fold scores, threshold,
  test and hard scores, served-system scores, latency; `models/`: the chosen router (A's head, 11 KB)

- `data/` (episode 12): `new_style_ep12.jsonl` (42 held-out messages, 5 styles) and `hard_style_train_ep12.jsonl`
  (36 hard-style training messages); `plan/teacher_mistakes_ep12.yaml` (5 hand-written wrong example replies)
- `distil/fresh.py`, `distil/evaluate.py`, `distil/gate.py`, `distil/risks.py`, `distil/app.py` (container entry)
- `plan/metrics_v2.yaml` (targets v2), `plan/drift.yaml` (alert rule); `models/v1/`, `models/v2/`; `models/` = shipped
- `CHANGELOG.md`, `SHIP.md`, `MODEL_CARD.md`, `ROLLOUT.md`, `Dockerfile` + `Dockerfile.dockerignore` (text only,
  build context `code/`), `requirements.txt`, `.env.example` (placeholder key)

## Serve it yourself

```sh
# after ./run.sh; the stub or a real endpoint must be at ANTHROPIC_BASE_URL (this course: 127.0.0.1 only)
uv run --offline --no-project --with-requirements requirements.txt uvicorn distil.app:app --port 8000
ROUTER_MODE=large_only ...   # rollback: every message to the large model (ROLLOUT.md)
```

## Notes

- The large model is a local stub. Its replies are example replies: correct ones copy the shop's label, 13 are
  hand-written mistakes. Its accuracy here is set by those files, not measured on any real model.
- Prices and volume are made up (USD 1.80 / USD 9.00 per million input / output tokens; 600,000 messages a month;
  USD 0.15 per server-hour). Check the provider's pricing page.
- Token counts come from a local tokenizer (SmolLM2-135M-Instruct), so they are estimates.
- Episode 11 results (made-up data): A agreed with the teacher on 116/132 out-of-fold, B on 90/132; A chosen;
  threshold 0.87 (26/132 to the large model; 0.95 agreement not reachable within the 20% cap). Test / hard against
  the shop's labels: large (stub) 45/47, 38/42; A 45/47, 31/42; B 37/47, 25/42; A trained on the shop's labels
  44/47, 36/42; served with fallback 47/47, 37/42, with 7/47 and 16/42 sent to the large model.
- Episode 12 results: new set v1 37/42 (9 fell back), v2 40/42 (9 fell back); large only (stub) 39/42. Gate with
  episode 10's targets BLOCKED for both; with targets v2 (Wilson low end, see CHANGELOG.md) v2 passes and ships.
- Timings are local, one machine. Licence tags are read from the cached model cards; education, not legal advice.
