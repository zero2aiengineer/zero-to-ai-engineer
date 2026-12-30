"""Print the on-screen tables from the saved runs (assist_*.json, spec_k4.json)."""
import json, glob, sys
mode = sys.argv[1] if len(sys.argv) > 1 else "all"
A = lambda dev, dt, tag: json.load(open(f"assist_{dev}_{dt}_{tag}.json"))["prompts"]
if mode in ("surprise", "all"):
    r = A("mps", "fp32", "run1")
    print("prompt    tokens  plain tok/s  assisted  speed-up")
    for k, v in r.items():
        print(f"{k:<9} {v['plain']['new_tokens']:>6}  {v['plain']['tok_s']:>11}  {v['assisted']['tok_s']:>8}  {v['speedup']:>8.2f}")
if mode in ("rate", "all"):
    s = json.load(open("spec_k4.json")); r1, r2 = A("mps", "fp32", "run1"), A("mps", "fp32", "run2")
    print("prompt    accept rate  speed-up run 1  run 2")
    for k in sorted(s, key=lambda k: (s[k]["accept_rate"], k)):
        print(f"{k:<9} {s[k]['accept_rate']:>11.2f}  {r1[k]['speedup_k4']:>14.2f}  {r2[k]['speedup_k4']:>5.2f}")
if mode in ("cpu", "all"):
    for tag in ("run1", "run2"):
        r = A("cpu", "fp32", tag); print("cpu default", tag, {k: v["speedup"] for k, v in r.items()})
    for tag in ("run1", "run2"):
        r = A("mps", "fp16", tag); print("mps fp16 best", tag, max(max(v["speedup"], v["speedup_k4"]) for v in r.values()))
if mode in ("ident", "all"):
    n = t = 0
    for f in glob.glob("assist_*_run*.json"):
        for v in json.load(open(f))["prompts"].values():
            for m in ("assisted", "assisted_k4"): n += 1; t += v["identical"][m]
    print(f"identical to plain greedy: {t} of {n}")
if mode in ("spec", "all"):
    s = json.load(open("spec_k4.json"))
    print("prompt    tokens  target passes  accepted  rate")
    for k, v in s.items():
        print(f"{k:<9} {v['new_tokens']:>6}  {v['target_passes']:>13}  {str(v['accepted'])+'/'+str(v['drafted']):>8}  {v['accept_rate']:.2f}")
    print(f"same as plain greedy: {sum(v['same_as_plain_greedy'] for v in s.values())} of {len(s)}")
if mode in ("pass", "cost"):
    dev, dt, tag = (sys.argv[2:5] + ["mps", "fp32", "run1"][len(sys.argv[2:5]):]) if len(sys.argv) > 2 else ("mps", "fp32", "run1")
    c = next(json.loads(l) for l in open(f"log_cost_{tag}_{dev}_{dt}.txt") if l.startswith("{"))
    if mode == "pass":
        print("one pass of the 360M target, ms (median of 20)")
        for n in (1, 5, 21): print(f"{n:>2} new token{'s' if n > 1 else ' '}  {c[f'target_{n}']:>5.2f}")
        print(f"one pass of the 135M draft: {c['draft_1']:.2f} ms")
    else:
        print(f"draft step {c['draft_1']:.2f} ms, target step {c['target_1']:.2f} ms")
        print(f"c = draft / target = {c['c']:.2f}")
