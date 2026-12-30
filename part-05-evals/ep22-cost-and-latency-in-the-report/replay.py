"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Data: runs_ep22.json (made-up example
run logs). The 'ask' scene talks to the local stub only."""
import code, io, contextlib
SCENES = {
 "hook": ['import json',
  'L = json.load(open("runs_ep22.json"))',
  'sum(r["pass"] for r in L["A"]) / 40',
  'sum(r["pass"] for r in L["B"]) / 40'],
 "ask": ['import os, time, anthropic',
  'client = anthropic.Anthropic()',
  'MODEL = os.environ["MODEL"]',
  'def ask(client, msgs):\n    t0 = time.perf_counter()\n    m = client.messages.create(\n        model=MODEL, max_tokens=300, messages=msgs)\n    s = time.perf_counter() - t0\n    return {"in": m.usage.input_tokens,\n            "out": m.usage.output_tokens,\n            "secs": round(s, 1)}\n',
  'q = "How long does UK delivery take?"',
  'ask(client, [{"role": "user", "content": q}])'],
 "log": ['len(L["A"]), len(L["B"])',
  'list(L["B"][0])',
  'r = L["B"][0]',
  'r["in"], r["out"], r["secs"], r["pass"]'],
 "price": ['PRICE = {"A": (0.62, 3.1), "B": (1.8, 9.0)}',
  'def usd(r, v):\n    i, o = PRICE[v]\n    return (r["in"] * i + r["out"] * o) / 1e6\n',
  'round(usd(r, "B"), 5)',
  'cost = {v: sum(usd(r, v) for r in L[v])\n        for v in "AB"}\n',
  '{v: round(cost[v], 4) for v in "AB"}'],
 "p50": ['from statistics import median',
  't = {v: [r["secs"] for r in L[v]] for v in "AB"}',
  'median(t["A"]), median(t["B"])',
  'round(sum(t["B"]) / 40, 2)'],
 "p95": ['from statistics import quantiles',
  'def p95(xs):\n    q = quantiles(xs, n=100, method="inclusive")\n    return q[94]\n',
  'round(p95(t["A"]), 2), round(p95(t["B"]), 2)',
  'sum(s > 3.5 for s in t["B"])', 'max(t["B"])'],
 "percorrect": ['ok = {v: sum(r["pass"] for r in L[v])\n      for v in "AB"}\n',
  'ok',
  'per = {v: cost[v] / ok[v] for v in "AB"}',
  '{v: round(1000 * per[v], 2) for v in "AB"}'],
 "fails": ['round(cost["B"] / cost["A"], 1)',
  'round(per["B"] / per["A"], 1)',
  '40 - ok["A"], round(1000 * cost["A"] / 40, 2)'],
 "report": ['def row(v):\n    a, b = ok[v] / 40, 1000 * per[v]\n    c, d = median(t[v]), p95(t[v])\n    s = f"{a:5.0%}{b:10.2f}{c:7.2f}{d:7.2f}"\n    print(v, s)\n',
  'print("v  pass USD/1k ok  p50 s  p95 s")',
  'row("A"); row("B")'],
 "decide": ['RULE = {"pass": 0.90, "p95": 5.0, "usd": 10.0}',
  'def ships(v):\n    return (ok[v] / 40 >= RULE["pass"]\n            and p95(t[v]) <= RULE["p95"]\n            and 1000 * per[v] <= RULE["usd"])\n',
  'ships("A"), ships("B")',
  'RULE["usd"] = 4.0',
  'ships("B")'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            if l or i == 0:
                print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
