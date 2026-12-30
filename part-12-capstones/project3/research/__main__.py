"""python -m research: rebuild the eval set from the data, check the plan, score the baseline, write results."""
import json, sys
from . import *
from .data import PROJECT

rows = build()
for name, out in [("tools", check_tools()), ("mcp", check_mcp()), ("eval set", check_evalset(rows))]:
    print(f"{name}:", out)
    if out.get("problems") or out.get("matches_tools_json") is False: sys.exit(1)
print("planted text:", scan_docs())
linked()
res = run(answer, rows)
s, g = score(res, rows)
b = budget(rows, res)
s_out = dict(s); s_out["note"] = "baseline: fixed script per question type, no model; latency local, one machine"
(PROJECT / "results" / "baseline.json").write_text(json.dumps({"scores": s_out, "per_task": g}, indent=1) + "\n")
(PROJECT / "results" / "baseline_traces.jsonl").write_text(
    "".join(json.dumps(sp) + "\n" for x in res for sp in x["trace"].spans))
(PROJECT / "plan" / "budget.md").write_text(
    "# Cost budget per task (estimate)\n\nTokens counted with the cached SmolLM2-135M-Instruct tokenizer: an estimate, "
    "every provider has its own tokenizer.\nMade-up prices: USD 1.80 per million input tokens, USD 9.00 per million "
    "output tokens. Check the provider's pricing page.\n\nMethod: one model call per tool call the baseline really made, "
    "plus a final answer; each call re-sends the system prompt, tool definitions, question and everything so far. "
    "Output per call is an assumption (60 tokens per tool step, 150 for the answer).\n\n"
    f"- fixed part (system prompt + tool definitions): {fixed()}\n- per task: {b}\n"
    "- hard cap per task (budgets.yaml): USD 0.06\n")
print("budget:", b)
report(s)
