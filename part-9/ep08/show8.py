"""Print the numbers shown on screen. Usage: show8.py pairs|checker|evals|steps|lr"""
import sys, pathlib, json, collections; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
c = sys.argv[1]
if c == "pairs":
    print(f"train {len(TRAIN)}  test {len(TEST)}")
    k = collections.Counter(r["kind"] for r in TRAIN)
    print("rejected:", ", ".join(f"{n} {k[n]}" for n in ("rude", "rambling", "promise")))
elif c == "checker":
    rows = TRAIN + TEST
    for side in ("chosen", "rejected"):
        s = [score(r[side]) for r in rows]
        print(f"{side:8} mean {sum(s)/len(s):.2f}   pass all 4: {sum(x == 4 for x in s)} of {len(s)}")
elif c in ("evals", "steps"):
    h = json.loads(pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "runs/runB/log_history.json").read_text())
    if c == "evals":
        print("epoch  loss   chosen  rejected  margin  acc")
        for e in [x for x in h if "eval_loss" in x]:
            print(f"{e.get('epoch', 0):<5.0f}  {e['eval_loss']:.3f}  {e['eval_rewards/chosen']:6.2f}  {e['eval_rewards/rejected']:8.2f}  {e['eval_rewards/margins']:6.2f}  {e['eval_rewards/accuracies']:.2f}")
    else:
        tr = [x for x in h if "loss" in x and "eval_loss" not in x]
        print(json.dumps({"loss": [round(x["loss"], 3) for x in tr], "margin": [round(x["rewards/margins"], 2) for x in tr]}))
elif c == "lr":
    for run, lr in (("runA", "5e-5"), ("runB", "2e-4"), ("runC", "5e-4")):
        h = json.loads(pathlib.Path("runs", run, "log_history.json").read_text())
        print(f"lr {lr}  train_loss {[x for x in h if 'train_loss' in x][0]['train_loss']:.3f}")
