"""Measure the merged router's throughput on this CPU (local, one machine): one message at a time and in batches of 32."""
import os, sys, json, pathlib, time, statistics
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
from data import texts
from transformers import AutoModelForSequenceClassification, AutoTokenizer
HERE = pathlib.Path(__file__).parent
torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained(HERE / "router18")
m = AutoModelForSequenceClassification.from_pretrained(HERE / "router18").eval()
with torch.no_grad():
    for x in texts[:20]: m(**tok([x], return_tensors="pt"))      # warm-up
    one = []
    for rep in range(3):
        for x in texts:
            t0 = time.perf_counter(); m(**tok([x], return_tensors="pt")); one.append((time.perf_counter() - t0) * 1000)
    bat = []
    for rep in range(3):
        for s in range(0, len(texts), 32):
            xs = texts[s:s + 32]
            t0 = time.perf_counter(); m(**tok(xs, padding=True, return_tensors="pt")); bat.append((time.perf_counter() - t0) * 1000 / len(xs))
r = {"texts": len(texts), "one_ms_median": round(statistics.median(one), 2), "one_ms_p95": round(sorted(one)[int(0.95 * len(one))], 2),
     "batch32_ms_per_msg_median": round(statistics.median(bat), 2), "threads": 4, "torch": torch.__version__}
r["one_per_s"] = round(1000 / r["one_ms_median"]); r["batch_per_s"] = round(1000 / r["batch32_ms_per_msg_median"])
print(json.dumps(r)); json.dump(r, open(HERE / "bench18.json", "w"))
