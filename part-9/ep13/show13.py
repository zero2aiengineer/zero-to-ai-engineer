"""Print the tables shown on screen from the saved runs (bench_run1/2.jsonl, gen_run2.log).

python show13.py [table|naive|same|mixed|all]
"""
import json, re, sys
runs = {k: {d["label"]: d for d in map(json.loads, open(f"bench_run{k}.jsonl"))} for k in (1, 2)}
r = runs[2]                      # the film shows run 2
mode = sys.argv[1] if len(sys.argv) > 1 else "table"

def table():
    print("way                 total s  tokens/s  slowest s")
    for lab, name in [("one_at_a_time", "one at a time"), ("naive_concurrent", "all at once, naive"),
                      ("static_batch", "batched together")]:
        d = r[lab]; print(f"{name:<20}{d['wall_s']:<9.2f}{d['tok_per_s']:<10.1f}{d['lat_max_s']:.2f}")

def naive():
    n, o = r["naive_concurrent"], r["one_at_a_time"]
    print("each request, s:")
    print(" ".join(f"{x:.2f}" for x in n["lat_each"]))
    print(f"alone, one at a time: {min(o['lat_each']):.2f} to {max(o['lat_each']):.2f} s each")
    print(f"tokens/s: {n['tok_per_s']} (one at a time: {o['tok_per_s']})")

def same():
    k = sum(a == b for a, b in zip(r["one_at_a_time"]["answers"], r["static_batch"]["answers"]))
    print(f"answers equal one-at-a-time: {k} of 8")

def mixed():
    m, s = r["static_mixed"], r["single_mixed"]
    log = [l for l in open("gen_run2.log") if "static_mixed" in l and "batch=8" in l][0]
    steps = int(re.search(r"steps=(\d+)", log).group(1))
    assert len(set(m["lat_each"])) == 1 and len(set(s["lat_each"][1:])) == 1
    print("way                  short ones wait   long one waits")
    print(f"{'static batch':<21}{m['lat_each'][1]:.2f} s{'':<12}{m['lat_each'][0]:.2f} s")
    print(f"{'sent one at a time':<21}{s['lat_each'][1]:.2f} s each{'':<7}{s['lat_each'][0]:.2f} s")
    print(f"batch ran {steps} steps x 8 rows = {steps * 8} token slots; {m['tokens']} tokens kept")

if mode in ("table", "all"): table()
if mode in ("naive", "all"): naive()
if mode in ("same", "all"): same()
if mode in ("mixed", "all"): mixed()
if mode == "all":
    print("run 1 totals:", [runs[1][l]["wall_s"] for l in ("one_at_a_time", "naive_concurrent", "static_batch")])
    print("first answer (real, SmolLM2-135M-Instruct):", r["one_at_a_time"]["answers"][0])
