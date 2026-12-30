"""Fine-tuning #18: what does Bookshop Helper's router cost? API vs rent vs buy.
EVERY PRICE HERE IS MADE UP for teaching. Check each provider's pricing page for real prices.
Throughput comes from bench18.json (measured on one machine)."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).parent
B = json.load(open(HERE / "bench18.json"))
HOURS = 730                      # hours in an average month (8,760 / 12)
VOLUMES = [1_000, 100_000, 10_000_000]

# (a) hosted LLM API, per message. MADE-UP prices and example token counts.
IN_PRICE, OUT_PRICE = 1.80, 9.00         # made-up: USD per million input / output tokens
IN_TOK, OUT_TOK = 200, 5                 # example: prompt + message in, one label out
def api_per_msg(): return (IN_TOK * IN_PRICE + OUT_TOK * OUT_PRICE) / 1e6
def api(n): return n * api_per_msg()

# (b) rent a server by the hour, kept on all month. MADE-UP prices.
CPU_HOUR, GPU_HOUR = 0.15, 1.20          # made-up: USD per server-hour
def rent(n, per_hour=CPU_HOUR): return servers(n) * per_hour * HOURS

# (c) buy a machine and run it. MADE-UP prices.
MACHINE, MONTHS = 2000, 36               # made-up: USD 2,000 machine over 3 years
WATTS, KWH = 80, 0.30                    # made-up: 80 W average, USD 0.30 per kWh
def power(): return WATTS / 1000 * HOURS * KWH
def buy(n): return servers(n) * (MACHINE / MONTHS + power())

# sizing from measured throughput (one message at a time, the slow case)
PEAK = 10                                # made-up: busiest hour = 10x the average rate
TARGET = 0.5                             # keep each server at most half busy at peak
def per_s(n): return n / (HOURS * 3600)
def servers(n): return max(1, math.ceil(per_s(n) * PEAK / (B["one_per_s"] * TARGET)))
def busy(n): return n * B["one_ms_median"] / 1000 / (servers(n) * HOURS * 3600)

# hidden costs: MADE-UP people time at a made-up USD 100 per hour
RATE = 100
HIDDEN = {"api":  {"setup_h": 8,  "month_h": 1},     # prompt upkeep, bill and error checks
          "rent": {"setup_h": 40, "month_h": 6},     # deploy, monitoring, patching, retraining
          "buy":  {"setup_h": 48, "month_h": 7}}     # same, plus hardware care
def people(kind): h = HIDDEN[kind]; return RATE * (h["setup_h"] / MONTHS + h["month_h"])
def allin(kind, n): return {"api": api, "rent": rent, "buy": buy}[kind](n) + people(kind)

def breakeven(f, g):
    """Smallest whole monthly volume where f(n) >= g(n), searching up to 1 billion."""
    lo, hi = 0, 1_000_000_000
    if f(hi) < g(hi): return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if f(mid) >= g(mid) else (mid, hi)
    return hi

def usd(x): return f"USD {x:,.2f}"
def short(n): return {1_000: "1k", 100_000: "100k", 10_000_000: "10M"}.get(n, f"{n:,}")

def section(name):
    if name == "bench":
        print(f"one at a time  {B['one_ms_median']} ms per message → {B['one_per_s']}/s")
        print(f"batches of 32  {B['batch32_ms_per_msg_median']} ms per message → {B['batch_per_s']:,}/s")
        print(f"p95 {B['one_ms_p95']} ms; {B['texts']} messages x 3, {B['threads']} threads")
    elif name == "api":
        print(f"per message  USD {api_per_msg():.6f}")
        for n in VOLUMES: print(f"{short(n):>5} a month  {usd(api(n))}")
    elif name == "size":
        for n in VOLUMES:
            print(f"{short(n):>4} peak {per_s(n)*PEAK:.3f}/s servers {servers(n)} busy {busy(n):.3%}")
        cap = B["one_per_s"] * TARGET / PEAK * HOURS * 3600
        print(f"one server's ceiling: {cap/1e6:.1f}M a month")
        print(f"CPU {usd(rent(10_000_000))}/month  GPU {usd(rent(10_000_000, GPU_HOUR))}/month")
    elif name == "buy":
        print(f"machine {usd(MACHINE / MONTHS)} + power {usd(power())} a month")
        print(f"= {usd(buy(1))} a month")
        print(f"pays back vs renting after {MACHINE / (CPU_HOUR * HOURS - power()):.1f} months")
    elif name == "table":
        print(f"{'a month':>8} {'API':>13} {'rent':>13} {'buy':>13}")
        for n in VOLUMES: print(f"{short(n):>8} {usd(api(n)):>13} {usd(rent(n)):>13} {usd(buy(n)):>13}")
        print(f"break-even API = rent at {breakeven(api, rent):,} messages")
        print(f"break-even API = buy  at {breakeven(api, buy):,} messages")
    elif name == "hidden":
        print(f"{'a month':>8} {'API':>13} {'rent':>13} {'buy':>13}   all-in")
        for n in VOLUMES: print(f"{short(n):>8} {usd(allin('api', n)):>13} {usd(allin('rent', n)):>13} {usd(allin('buy', n)):>13}")
        print(f"break-even API = rent at {breakeven(lambda n: allin('api', n), lambda n: allin('rent', n)):,} messages")
        print(f"break-even API = buy  at {breakeven(lambda n: allin('api', n), lambda n: allin('buy', n)):,} messages")
    elif name == "people":
        for k in HIDDEN: print(f"{k:>4} USD {people(k):,.2f} a month")
    elif name == "flip":
        keep = HIDDEN["buy"]["month_h"]
        for h in (7, 6, 5):
            HIDDEN["buy"]["month_h"] = h
            print(f"buy needs {h} h a month → 10M all-in: rent {usd(allin('rent', 10_000_000))}, buy {usd(allin('buy', 10_000_000))}")
        HIDDEN["buy"]["month_h"] = keep

if __name__ == "__main__":
    for s in sys.argv[1:] or ["bench", "api", "size", "buy", "table", "people", "hidden", "flip"]:
        print(f"== {s}"); section(s)
