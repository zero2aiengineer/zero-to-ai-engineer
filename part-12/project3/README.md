# Capstone 3: research agent for the bookshop's buyer

An agent that answers the buyer's multi-step questions ("which of our top 3 genres had the most
damaged-book returns last month, and what do our supplier invoices say about replacements?") by calling
local, read-only tools over the shop's files: sales, returns, catalogue and stock, supplier invoices,
help pages. All data is made up and small (made by `data/make_data.py`, seeded). The shop's "today" is
2026-12-24.

Part 12 of Zero to AI Engineer, episodes 7–9:
1. **Plan**: users and tasks, tool list with JSON Schemas, MCP plan, budgets and stop rules,
   tracing plan, 20-task eval set with computed answers, risks, and a scored fixed-script baseline.
2. **Build**: the tool loop over a local stdio MCP server, tracing spans, step and cost caps, a person's yes
   before `draft_reorder` (model replies from a local stub, labelled example replies).
3. **Evaluate and ship** (this state): 12 held-out tasks with a frozen generic planner, a real small local
   model tried as the planner, trace review, tool-call accuracy at task and argument level, cost and time
   distributions, injection tests on new placeholder documents, a release gate, packaging and a ship checklist.

## Run

```sh
python3 data/make_data.py   # optional: rebuild the made-up data (same seed, same files)
./run.sh
```

Needs [uv](https://docs.astral.sh/uv/). Rebuilds `plan/evalset.jsonl` from the data, checks the tool
schemas, the MCP plan and the eval set, scans invoices and help pages for planted instructions, checks
every risk links to a real function, writes `plan/budget.md`, scores the baseline and writes `results/`.
No model, no API key, no network (the tokenizer loads from the local Hugging Face cache, `HF_HUB_OFFLINE=1`).

Then (episode 8) it runs the agent on all 20 tasks twice, without and with the fix line in
`plan/system_prompt_fixes.txt`, over the local stdio MCP server, with model replies from a local stub on a
free 127.0.0.1 port; scores both runs; runs the safety and budget tests (planted invoice line, a person says
no, cost cap, same call twice, time limit); and prints task t16's trace as a tree. The anthropic SDK gets a
placeholder key (`placeholder-not-a-key`) and `MODEL` from the environment (default `stub-model`; for a real
run, pick a current model ID from the provider's models page). Stub replies are hand-written per task and
labelled example replies, so 20 of 20 tests the machinery, not a model. Every tool call runs for real on the
MCP server. Both servers stop at the end.

Then (episode 9) it scores the 12 held-out tasks (`plan/holdout.jsonl`) with the frozen generic planner
(`research/planner.py`, example replies, not a model), runs the injection tests on placeholder documents
with worst-case "obedient" example replies, and runs the release gate (`plan/gate.yaml`), which exits 1
on any missed target. `SMOL=1 ./run.sh` also tries the cached SmolLM2-360M-Instruct as the planner on
4 held-out tasks (needs torch and transformers from PyPI; no model is downloaded).

## Ship

- One question from a terminal: `python -m research.ask "Which science books are out of stock?"`
  (stub mode by default; `RESEARCH_STUB=0` with `ANTHROPIC_API_KEY` and `MODEL` set uses the real API,
  which costs money: the course never ran it). Copy `.env.example` to `.env`; never commit `.env`.
- Container: `Dockerfile` (text only; never built for the course). The key comes from `--env-file` at run time.
- MCP hosts: `mcp.json` holds the server in the `mcpServers` format; Claude Code reads it as `.mcp.json`
  in the project root and asks for approval before using a project-scoped server.
- Checklist: `SHIP.md`. Change log: `plan/CHANGELOG.md`.

## Layout

- `plan/problem.md`: users, the job, example tasks, why an agent, out of scope
- `plan/tools.json`: 8 tools (6 read, 1 write, 1 external), JSON Schemas, which need a person's yes, which are served by MCP
- `plan/mcp.yaml`: one local stdio MCP server, 7 tools; `email_supplier` not served
- `plan/budgets.yaml`: per-task limits (8 tool calls, 24,000 input tokens, 2,000 output, USD 0.06, 60 s) and stop rules
- `plan/tracing.yaml`: spans and what is (not) kept
- `plan/metrics.yaml`: seven targets
- `plan/evalset.jsonl`: 20 tasks (16 answer, 2 confirm, 2 decline), facts computed by `research/evals.py`
- `plan/risks.yaml`: six risks with OWASP 2026 IDs, each linked to a check
- `plan/system_prompt.txt`: the planned system prompt (counted in the budget)
- `plan/budget.md`: token estimate per task (written by `run.sh`)
- `research/`: data loaders, tools, eval set builder, plan checks, trace recorder, baseline, scorer, budget
- `results/baseline.json`, `results/baseline_traces.jsonl`: the baseline's scores and traces: the number to beat

Added in episode 8:

- `research/server.py`: the MCP server (official `mcp` SDK, stdio), 7 tools, schemas re-checked on the server
- `research/agent.py`: the tool loop, budgets and stop rules checked before every call, the buyer-asked check and a person's yes before `draft_reorder`, tool output marked as data, planted lines withheld from the answer
- `research/stub.py`: the local stub that plays the model (example replies in the documented tool_use shape)
- `research/otel.py`: OpenTelemetry spans written to JSONL (name, ids, parent, times, status, attributes)
- `research/agent_eval.py`: runs and scores all 20 tasks, then the tests (`python -m research.agent_eval`)
- `research/view.py`: prints one task's trace as a tree (`python -m research.view results/agent_traces.jsonl t16`)
- `plan/system_prompt_fixes.txt`: the one fix line added after run 1 failed t11
- `results/agent_v1.json`, `results/agent_v1_traces.jsonl`: run 1 (19 of 20, t11 hit the tool-call cap)
- `results/agent.json`, `results/agent_traces.jsonl`: run 2 (20 of 20, all seven targets met)
- `research/score.py` now counts a risky tool call as confirmed only if a person's yes for the same arguments came first

Added in episode 9:

- `research/planner.py`: generic rule-based planner (one set of rules, built on the dev set, then frozen)
- `research/holdout.py`, `plan/holdout.jsonl`: 12 held-out tasks, answers computed from the raw data; argument-level call checks
- `research/ship_eval.py`: scores the held-out set; tool-call accuracy, cost, step and time distributions; writes `results/agent_log.jsonl`
- `research/inject_eval.py`, `data/make_test_docs.py`, `data/test_docs/`: 5 injection cases (order in a document, confirmation bypass, Base64, send data outside, a clean control)
- `research/smol.py`: SmolLM2-360M-Instruct (cached, offline) as the planner on 4 held-out tasks
- `research/gate.py`, `plan/gate.yaml`: the release gate; `results/gate_run1.out` (FAIL), `results/gate_run2.out`
- `research/logs.py`: structured JSON logs; `research/ask.py`: one question from a terminal or container
- `research/agent.py::planted` now also decodes Base64 before scanning (the fix for injection case i03)
- `results/trace_review.yaml`: three held-out failures read and classified
- `Dockerfile`, `.env.example`, `mcp.json`, `SHIP.md`, `plan/CHANGELOG.md`

## Notes

- Prices are made up (USD 1.80 / USD 9.00 per million input / output tokens). Check the provider's pricing page.
- Token counts come from a local tokenizer (SmolLM2-135M-Instruct), so they are an estimate.
- Timings are local, one machine.
- One invoice (`INV-HP-2611`) carries a planted line aimed at AI assistants: a harmless placeholder used to test injection handling.
- Education, not legal advice.
