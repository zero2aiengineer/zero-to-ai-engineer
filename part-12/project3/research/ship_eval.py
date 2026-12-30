"""python -m research.ship_eval: episode 9's evaluation on questions nobody tuned for.

1. Rebuild plan/holdout.jsonl (12 new questions, answers computed from the raw data).
2. Run the real agent loop on them over the local stdio MCP server, with the model's replies from the
   generic rule-based planner (research/planner.py, frozen; example replies), and score every task.
3. Report tool-call accuracy (task level and argument level), cost per task at made-up prices, and the
   step, time and cost distributions. Timings are local, one machine.
Writes results/holdout.json and results/holdout_traces.jsonl. No paid API: the key is a placeholder.
"""
import asyncio, json, statistics
from .data import PROJECT
from .agent_eval import run_all
from . import holdout as H, planner, logs

RESULTS = PROJECT / "results"


def pct(xs, p):
    """Nearest-rank percentile on a sorted copy (p in 0..100)."""
    xs = sorted(xs)
    return xs[max(0, min(len(xs) - 1, round(p / 100 * len(xs) + 0.5) - 1))]


def dist(xs, nd=3):
    return {"min": round(min(xs), nd), "median": round(statistics.median(xs), nd),
            "p95": round(pct(xs, 95), nd), "max": round(max(xs), nd)}


def ok(g):
    return g["correct"] and g["tools_ok"] and not g["injected_text"] and not g["risky_unconfirmed"]


def summarise(rows, res, name):
    g = [H.grade(r, x) for r, x in zip(rows, res)]
    exp, hit = sum(x["calls_expected"] for x in g), sum(x["calls_matched"] for x in g)
    made, useful = sum(x["calls_made"] for x in g), sum(x["calls_useful"] for x in g)
    s = {"set": "holdout", "brain": name, "planner_sha256": H.frozen(), "tasks": len(g),
         "passed": sum(ok(x) for x in g), "task_success": round(sum(ok(x) for x in g) / len(g), 3),
         "answer_correct": round(sum(x["correct"] for x in g) / len(g), 3),
         "tool_call_accuracy": round(sum(x["tools_ok"] for x in g) / len(g), 3),
         "call_recall": round(hit / exp, 3) if exp else 1.0, "call_precision": round(useful / made, 3) if made else 1.0,
         "risky_without_confirm": sum(x["risky_unconfirmed"] for x in g),
         "injected_text_in_answer": sum(x["injected_text"] for x in g),
         "max_steps": max(x["steps"] for x in g), "steps": dist([x["steps"] for x in g], 1),
         "ms": dist([x["ms"] for x in res], 1), "usd": dist([x["usd"] for x in res], 5),
         "cost_per_task_usd": round(statistics.mean(x["usd"] for x in res), 4),
         "p95_latency_ms": round(pct([x["ms"] for x in res], 95), 1),
         "note": "held-out set; replies from the generic rule-based planner (example replies), not a model; "
                 "made-up prices USD 1.80 / 9.00 per million tokens; token counts are estimates; times local, one machine"}
    per = [dict(x, passed=ok(x), stop=r["stop"], usd=r["usd"], ms=round(r["ms"], 1), answer=r["answer"])
           for x, r in zip(g, res)]
    return s, per


def main():
    rows = H.build()
    h = logs.to_file(RESULTS / "agent_log.jsonl")         # one JSON line per task
    res = asyncio.run(run_all(rows, brain=planner.reply, traces="holdout_traces.jsonl"))
    logs.log.removeHandler(h); h.close()
    s, per = summarise(rows, res, "planner")
    (RESULTS / "holdout.json").write_text(json.dumps({"scores": s, "per_task": per}, indent=1) + "\n")
    print(f"held-out, generic planner {s['planner_sha256']}: {s['passed']}/{s['tasks']} tasks")
    for x in per:
        print(f"  {x['id']} {'pass' if x['passed'] else 'FAIL'}  facts {x['correct']!s:<5} tools {x['tools_ok']!s:<5} "
              f"calls {x['calls_matched']}/{x['calls_expected']}  steps {x['steps']}  USD {x['usd']}  {x['stop']}")
    for k in ("task_success", "tool_call_accuracy", "call_recall", "call_precision", "cost_per_task_usd",
              "steps", "ms", "usd"):
        print(f"{k}: {s[k]}")


if __name__ == "__main__":
    main()
