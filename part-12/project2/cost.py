"""Cost per document and a monthly projection (Capstone #6). Part 8 #12 (cost dashboards and budgets).

Prices are MADE UP: USD 1.80 per million input tokens, USD 9.00 per million output tokens; check the provider's
pricing page. Token counts come from the stub's usage field: EXAMPLE values (documented image-token formula
plus fixed prompt and output sizes), not a measurement. Volumes are made up.
Usage: python cost.py RUN_DIR
"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from plan import PRICE_IN, PRICE_OUT, usd_per_doc as worst_case

VOLUMES = {"plan (60 a week)": 260, "made-up growth": 2000}   # invoices a month, made up


def dashboard(results):
    calls = [r for r in results if r["usage"]]
    tin = sum(r["usage"]["input_tokens"] for r in calls)
    tout = sum(r["usage"]["output_tokens"] for r in calls)
    usd = tin * PRICE_IN / 1e6 + tout * PRICE_OUT / 1e6
    per_doc = usd / len(results)
    return {
        "documents": len(results), "model_calls": len(calls), "share_needing_model": round(len(calls) / len(results), 3),
        "input_tokens": tin, "output_tokens": tout,
        "usd_per_doc": round(per_doc, 6), "usd_worst_case_per_doc": worst_case(),
        "usd_per_month": {k: round(per_doc * v, 2) for k, v in VOLUMES.items()},
        "usd_per_month_worst_case": {k: round(worst_case() * v, 2) for k, v in VOLUMES.items()},
    }


if __name__ == "__main__":
    print(json.dumps(dashboard(json.loads((pathlib.Path(sys.argv[1]) / "results.json").read_text())), indent=1))
