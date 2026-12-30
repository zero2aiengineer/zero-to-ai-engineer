"""Step 4: a confidence threshold. Pick it on out-of-fold training predictions (never on test or hard),
then (--apply) use it once on test and hard: how many go to a human, how accurate the rest are."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).parent
P = json.load(open(HERE / "probs.json"))
LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]
TARGET = 0.95                              # wanted accuracy on the messages we answer
def table(s):
    conf = np.array([max(p) for p in P[s]]); right = np.array([int(np.argmax(p)) == t for p, t in zip(P[s], P[s + "_y"])])
    return conf, right
def boot(r, seed=9, n=10_000):
    r = np.asarray(r, float); rng = np.random.default_rng(seed)
    return np.percentile(r[rng.integers(0, len(r), (n, len(r)))].mean(1), [2.5, 97.5])
if "--apply" not in sys.argv:
    conf, right = table("oof")
    print("threshold  to human  accuracy of the rest")
    pick = None
    for th in [round(x, 2) for x in np.arange(0.5, 0.96, 0.05)]:
        keep = conf >= th; acc = right[keep].mean()
        if th in (0.5, 0.6, 0.7, 0.75, 0.8, 0.9): print(f"{th:<10} {(~keep).sum():>3}/133   {acc:.3f}")
        if pick is None and acc >= TARGET: pick = th
    print(f"picked {pick}: lowest with {TARGET} or more")
    json.dump({"threshold": pick}, open(HERE / "threshold.json", "w"))
else:
    pick = json.load(open(HERE / "threshold.json"))["threshold"]
    print("set   to human    answered right   all   errors caught")
    for s in ["test", "hard"]:
        conf, right = table(s); keep = conf >= pick
        print(f"{s:<5} {(~keep).sum():>2}/{len(conf)} ({(~keep).mean():.0%})  {right[keep].sum()}/{keep.sum()} = {right[keep].mean():.3f}"
              f"    {right.mean():.3f} {(~right & ~keep).sum():>3} of {(~right).sum()}")
    conf, right = table("hard"); keep = conf >= pick; lo, hi = boot(right[keep])
    print(f"hard answered, 95% interval: {lo:.3f} to {hi:.3f}")
    for x, p, t, k in zip(P["hard_text"], P["hard"], P["hard_y"], keep):
        if k and int(np.argmax(p)) != t: print(f"sure but wrong: {x!r} {LABELS[int(np.argmax(p))]} {max(p):.2f}")
