"""Monthly bill: today (large model on every message) vs the plan (local server + fallback calls).
All prices and the volume are MADE UP (plan/cost.yaml). Token counts are local-tokenizer estimates."""
import yaml
from .data import PROJECT
C = yaml.safe_load((PROJECT / "plan" / "cost.yaml").read_text())

def per_message(tin, tout):
    p = C["large_model"]
    return (tin * p["usd_per_million_input"] + tout * p["usd_per_million_output"]) / 1e6
def today(tin, tout): return C["messages_per_month"] * per_message(tin, tout)
def local(): return C["local"]["usd_per_server_hour"] * C["local"]["hours_per_month"] * C["local"]["servers"]
def planned(tin, tout, fallback_rate): return local() + fallback_rate * today(tin, tout)
def bill(tin, tout, fallback_rate=0.20):
    t, p = today(tin, tout), planned(tin, tout, fallback_rate)
    print(f"per message  USD {per_message(tin, tout):.6f}  (made-up prices)")
    print(f"today        USD {t:,.2f} a month for {C['messages_per_month']:,}")
    print(f"plan         USD {local():,.2f} server + {fallback_rate:.0%} fallback")
    print(f"           = USD {p:,.2f} a month ({p / t:.0%} of today)")
