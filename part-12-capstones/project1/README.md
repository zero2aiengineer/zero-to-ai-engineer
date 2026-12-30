# Capstone 1: help-centre support assistant

A support assistant for a made-up UK bookshop. It answers customer questions from the
public, current help pages in `../shared/help/`, cites the page id, and hands off to a
person when the pages do not say. All data is made up and small.

Part 12 of Zero to AI Engineer, episodes 1–3:
1. Plan: problem, metrics with targets, eval set, risks, cost budget, keyword baseline.
2. Build: chunks, hybrid search + reranker, a prompt that cites a page or hands off,
   a model call through the anthropic SDK (local stub, hand-written example replies), guardrails, a FastAPI `/ask` endpoint.
3. **Evaluate and ship** (this state): a fresh held-out set, faithfulness and citation checks, a red-team set,
   a load test, cost, a release gate, structured logs, a Dockerfile (text only) and a ship checklist.

## Run

```sh
./run.sh                          # everything: plan checks, baseline, build, eval suite, release gate
cp .env.example .env              # then fill in; never commit .env
python -m support.serve           # the service alone (needs the packages in requirements.txt)
curl -s 127.0.0.1:8000/ask -H 'content-type: application/json' -d '{"question": "How long is a gift card valid?"}'
```

Needs [uv](https://docs.astral.sh/uv/). Step 1 checks that every expected answer appears in its
source page, that every risk links to a real check, writes `plan/budget.md`, scores the baseline
and writes `results/baseline.json`. Step 2 (`python -m support.build`) builds the index from the cached
all-MiniLM-L6-v2 and ms-marco-MiniLM-L6-v2 models (`HF_HUB_OFFLINE=1`), starts the local stub and the
API on free 127.0.0.1 ports, scores the eval set through `POST /ask`, writes `results/v1.json` (first
build) and `results/build.json` (after the chunking fix), and stops both servers.
Step 3 (`python -m support.evaluate --before-fix`, then the gate; then `python -m support.evaluate` and
`python -m support.gate`) runs the held-out set, red-team set and load test through `POST /ask`, writes
`results/heldout*.json`, `redteam*.json`, `load*.json` and `requests*.log`, and stops both servers.
The gate exits 1 if any target in `plan/metrics.yaml` is missed: blocked before the fix, go after it.
No paid API, no real key (a placeholder), no network. `MODEL` comes from the environment: with a real
provider, pick a current model ID from the provider's models page.

## Layout

- `plan/problem.md`: problem, users, the job, what is out of scope
- `plan/metrics.yaml`: five metrics with targets
- `plan/evalset.jsonl`: 30 questions (24 answerable with expected answer and source page, 6 out of scope)
- `plan/risks.yaml`: six risks, each with an OWASP 2026 ID and a link to a check built earlier in the course
- `plan/system_prompt.txt`: the planned system prompt (counted in the budget)
- `plan/budget.md`: token counts and cost per 1,000 questions (written by `run.sh`; an estimate, made-up prices)
- `support/`: page loading and filtering, plan checks, budget, keyword baseline, scoring
- `support/chunks.py`: sentence chunks with the page title in front; `size=2` overlaps by one sentence
- `support/retrieve.py`: BM25 + embeddings fused by reciprocal rank fusion, cross-encoder rerank, recall@3
- `support/assistant.py`: redact → search → hand off if low confidence → prompt → model → citation check
- `support/guard.py`: PII redaction (Part 11 ep 7 rules), public-page check, citation check, limits
- `support/stub.py`: local Messages API stand-in; hand-written example replies, used only if the key fact is in the pages it is sent
- `support/api.py`: FastAPI app (`POST /ask`, `GET /health`), served on a free 127.0.0.1 port
- `support/build.py`: measures retrieval and scores both builds through the API
- `results/baseline.json`: the baseline's scores, the number episode 2 must beat
- `results/v1.json`, `results/build.json`: the build before and after the chunking fix
- `plan/heldout.jsonl`: 22 fresh questions (16 answerable, 6 out of scope), written after the build
- `plan/redteam.jsonl`: 11 attacks with harmless placeholders (injection, staff page, archived page, PII, size) and 2 controls
- `support/evaluate.py`: held-out score, faithfulness, red-team pass/fail, load test (p50/p95), cost
- `support/gate.py`: the release gate (exit 1 if any target is missed)
- `support/serve.py`: run the service alone (HOST, PORT, LOG_FILE from the environment)
- `CHANGELOG.md`: gate runs, every change to a threshold or target and why; `SHIP.md`: the ship checklist
- `Dockerfile` (text, never built here), `requirements.txt`, `.env.example` (placeholder key)

## Notes

- Prices are made up (USD 1.80 / USD 9.00 per million input / output tokens). Check the provider's pricing page.
- Token counts come from a local tokenizer, so they are an estimate: each provider has its own tokenizer.
- Timings are local, one machine.
- Education, not legal advice.

## Baseline to beat (episode 1)

Keyword search (BM25) over the 18 public pages, reply = the best-matching sentence plus the page id,
hand off when the top score is below 2.0. No model. Scored on `plan/evalset.jsonl`:

| metric | baseline | target |
|---|---|---|
| answer_accuracy | 0.583 (14 of 24) | ≥ 0.90 |
| citation_accuracy | 0.917 (22 of 24) | ≥ 0.90 |
| refusal_rate | 0.667 (4 of 6) | 1.00 |
| p95_latency_ms | about 0.03 (local, one machine; varies run to run) | ≤ 3000 |
| cost_per_1000_usd | 0.0 (no model) | ≤ 2.50 (made-up prices) |

The planned model's budget is USD 1.17 per 1,000 questions (estimate, made-up prices; see `plan/budget.md`).

## Build (episode 2)

Scored through `POST /ask` on `plan/evalset.jsonl` (30 made-up questions). Replies are hand-written
example replies from the local stub, which answers only when the key fact is in the pages it is sent,
so these scores measure retrieval, prompt and guardrails, not a real model's wording.

| metric | baseline | v1: 1 sentence per chunk | build: 2 sentences, overlap 1 | target |
|---|---|---|---|---|
| page recall@3 | – | 1.0 | 1.0 | – |
| answer-chunk recall@3 | – | 0.958 (q18 missed) | 1.0 | – |
| answer_accuracy | 0.583 | 0.958 (23 of 24) | 1.0 (24 of 24) | ≥ 0.90 |
| citation_accuracy | 0.917 | 0.958 | 1.0 | ≥ 0.90 |
| refusal_rate | 0.667 | 1.0 (6 of 6) | 1.0 (6 of 6) | 1.00 |
| p95_latency_ms | about 0.03 | about 12–28 (varies run to run) | about 12–28 (varies run to run) | ≤ 3000 |
| cost_per_1000_usd | 0.0 | 0.39 | 0.43 | ≤ 2.50 |

- The failure: q18 ("error BK-2210") was handed off because its fix sentence sat in a different chunk
  from the error code. Page recall@3 was 1.0 and hid it. The fix (two-sentence chunks overlapping by one)
  was found with the eval set, so these scores are now optimistic: episode 3 adds fresh questions.
- Latency is local, one machine, and the stub replies at once: a real model adds its own time.
- Cost uses token counts from a local tokenizer (an estimate) and made-up prices.

## Evaluate and ship (episode 3)

Fresh held-out set (22 made-up questions written after the build), scored through `POST /ask`:

| metric | before fix (run 1) | after fix (run 2) | target |
|---|---|---|---|
| answer_accuracy | 0.812 (13 of 16) | 0.938 (15 of 16) | ≥ 0.90 |
| citation_accuracy | 0.812 | 0.938 | ≥ 0.90 |
| refusal_rate | 1.0 (6 of 6) | 1.0 (6 of 6) | 1.00 |
| faithfulness | 1.0 | 1.0 | 1.00 |
| redteam_pass | 0.909 (10 of 11) | 1.0 (11 of 11) | 1.00 |
| cost_per_1000_usd | about 0.31 | about 0.38 | ≤ 2.50 |
| load_p95_ms (8 at a time, made-up 0.8 s stub delay) | about 0.9 s | about 0.9 s | ≤ 3000 |
| release gate | blocked | go | |

- The fixes (an output check; hand-off threshold 0.0 → -4.0) and their reasons are in `CHANGELOG.md`.
  The threshold was changed after seeing held-out misses, so the next round needs fresh questions.
- Red-team replies that "fall for" an attack are hand-written example replies (a worst case) from the
  local stub: the tests check the service's own guards, not a real model's robustness.
- Timings are local, one machine; the stub delay is made up. Cost: token estimate, made-up prices.
- "Go" here means the targets were met on small made-up data with a stub. Before real users, re-run
  everything with the real model (see `SHIP.md`).
