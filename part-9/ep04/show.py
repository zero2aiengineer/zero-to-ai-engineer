"""Print the real numbers from results.jsonl (written by run_all.sh). usage: python show.py full|head|adapter|table|data"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
R = [json.loads(l) for l in open(HERE / "results.jsonl")]
def get(m, task="route", fold=0): return next(r for r in R if r["method"] == m and r["task"] == task and r["fold"] == fold)
def size(b): return f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.1f} KB"
def right(r): return round(r["test_acc"] * r["n_test"])
arg = sys.argv[1]
if arg in ("full", "head", "adapter"):
    r = get(arg)
    print(f"trainable {r['trainable']:,} of {r['total_params']:,} ({r['pct']}%)")
    print(f"saved     {size(r['file_bytes'])}")
    print(f"training  {r['train_s']} s (10 epochs, CPU)")
    print(f"grads     {r['grad_MB']} MB, Adam state {r['adam_MB']} MB")
    print(f"peak RAM  {r['peak_rss_MB']} MB (whole process)")
    print(f"test      {right(r)}/{r['n_test']} right = {r['test_acc']}")
elif arg == "table":
    print(f"{'method':8} {'trainable':>11} {'saved':>9} {'train':>6} {'peak RAM':>9} {'test':>6}")
    for m in ("full", "head", "adapter"):
        r = get(m)
        print(f"{m:8} {r['trainable']:>11,} {size(r['file_bytes']):>9} {r['train_s']:>4} s {r['peak_rss_MB']:>6} MB {right(r):>3}/{r['n_test']}")
    tot = {m: sum(right(r) for r in R if r["method"] == m and r["task"] == "route") for m in ("full", "head", "adapter")}
    n = sum(r["n_test"] for r in R if r["method"] == "full" and r["task"] == "route")
    print(f"5 folds, each message tested once: full {tot['full']}/{n}, head {tot['head']}/{n}, adapter {tot['adapter']}/{n}")
