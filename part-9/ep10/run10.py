"""Fit the four routers on the episode-1 split; save predictions on the 47-message test set and the 42-message hard set."""
import json, time, sys, pathlib, torch
sys.path.insert(0, str(pathlib.Path(__file__).parent))
torch.set_num_threads(4)
from models10 import *
from data import tr, te
out = {"te": [int(i) for i in te], "y_te": [y[i] for i in te], "y_hard": hard_y}
for name, fit in [("majority", fit_majority), ("rules", fit_rules), ("logreg", fit_logreg), ("lora", fit_lora)]:
    t0 = time.perf_counter(); f = fit(list(tr)); s = time.perf_counter() - t0
    out[name] = {"te": f([texts[i] for i in te]), "hard": f(hard_texts), "fit_s": round(s, 1)}
    a = np.mean(np.array(out[name]["te"]) == out["y_te"]); h = np.mean(np.array(out[name]["hard"]) == hard_y)
    print(f"{name:9s} test {a:.3f}  hard {h:.3f}  fit {s:.1f} s")
json.dump(out, open("preds.json", "w"))
