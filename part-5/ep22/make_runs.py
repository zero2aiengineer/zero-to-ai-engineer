"""One-off helper that wrote shared/runs_ep22.json, made-up example run logs
for Evals #22 (no model was called). Two versions of Bookshop Helper answer
the 10 shared cases 4 times each (40 logged answers per version). Each row
logs input and output tokens (example values), seconds (example values) and
pass (1) or fail (0). Pass/fail was chosen by hand: A fails every run of
c02, c05 and c10 (as in replies_v1); B fails only c05 run 3 and c10 run 2.
A fixed seed only spreads the token counts and times."""
import json, random
rng = random.Random(22)
cases = [f"c{i:02d}" for i in range(1, 11)]
fail = {"A": {f"{c}-{r}" for c in ("c02", "c05", "c10") for r in range(1, 5)},
        "B": {"c05-3", "c10-2"}}
shape = {"A": (900, 120, 1.2), "B": (1500, 150, 2.4)}
out = {}
for v, (tin, tout, sec) in shape.items():
    rows = []
    for c in cases:
        for r in range(1, 5):
            rid = f"{c}-{r}"
            s = sec * rng.lognormvariate(0, 0.35)
            rows.append({"id": rid, "in": tin + rng.randint(-20, 20),
                         "out": tout + rng.randint(-20, 20),
                         "secs": round(s, 1), "pass": int(rid not in fail[v])})
    out[v] = rows
note = ("Example run logs, made up for teaching. Not from a real model. Versions A and B of Bookshop Helper "
        "each answer the 10 cases in cases.jsonl 4 times (ids c01-1 to c10-4). in/out = example token counts, "
        "secs = example seconds per answer, pass = 1 or 0. A passes 28 of 40, B passes 38 of 40.")
lines = ['{', '"_note": ' + json.dumps(note) + ',']
for k, v in enumerate(out):
    lines.append(f'"{v}": [')
    lines += ["  " + json.dumps(r) + ("," if i < 39 else "") for i, r in enumerate(out[v])]
    lines.append("]" + ("," if k == 0 else ""))
lines.append("}")
open("runs_ep22.json", "w").write("\n".join(lines) + "\n")
