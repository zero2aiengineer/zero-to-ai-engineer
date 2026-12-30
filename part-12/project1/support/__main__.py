"""python -m support: check the plan, write the budget, score the baseline."""
import sys
from . import *
from .pages import PROJECT

rows = load_evalset()
v = verify(rows)
print("eval set:", v)
if v["problems"]:
    sys.exit(1)
linked(load_risks())
b = budget([r["q"] for r in rows])
(PROJECT / "plan" / "budget.md").write_text(
    "# Cost budget (estimate)\n\nTokens counted with the cached SmolLM2-135M-Instruct tokenizer: an estimate, "
    "every provider has its own tokenizer.\nMade-up prices: USD 1.80 per million input tokens, USD 9.00 per "
    "million output tokens. Check the provider's pricing page.\n\n"
    f"- public help pages: {page_tokens()}\n- per question: {b}\n"
    f"- output tokens ({b['output']}) are an assumption, not a measurement.\n")
print("budget:", b)
report(score(run(ask, rows)))
