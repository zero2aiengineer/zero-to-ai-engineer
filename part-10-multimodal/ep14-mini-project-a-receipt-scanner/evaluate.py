"""Score the batch (See and Hear #14): routes, field accuracy, CER, cost, latency.

Costs use MADE-UP prices (check the provider's pricing page for real ones).
Times are local, one machine. Vision-model replies are example replies.
"""
import json, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from decimal import Decimal
from PIL import Image
from cer import cer
from scanner import parse, tesseract, vision

IN_USD, OUT_USD = Decimal("1.83"), Decimal("9.17")      # made-up USD per million tokens
PROMPT, OUT_TOK = 95, 120                                  # example values
FIELDS = ["order_id", "date", "items", "subtotal", "postage", "total"]
truth = json.load(open("truth.json"))
res = {r["file"]: r for r in json.load(open("results.json"))}


def norm(f):
    f = dict(f)
    f["items"] = [[i["title"], i["price"]] if isinstance(i, dict) else list(i) for i in f.get("items", [])]
    return f


def right(got, want):
    g, w = norm(got), norm(want)
    return [k for k in FIELDS if str(g.get(k)) == str(w[k])]


def image_tokens(path):
    w, h = Image.open(path).size
    return math.ceil(w / 28) * math.ceil(h / 28)


def usd(t_in, t_out):
    return (t_in * IN_USD + t_out * OUT_USD) / 1_000_000


routes = Counter(r["route"] for r in res.values())
print("final route:", dict(routes))
print("status:", dict(Counter(r["status"] for r in res.values())))
print("review:", [p for p, r in res.items() if r["status"] == "review"])

score = {"tesseract": 0, "vision OCR": 0, "routed": 0}
cers = {"tesseract": [], "vision OCR": []}
wrong_ok = []
for p, t in truth.items():
    text = "\n".join(t["text"])
    for name, read in [("tesseract", tesseract), ("vision OCR", vision)]:
        out = read(p)
        cers[name].append(cer(text, out))
        score[name] += len(right(parse(out), t["fields"]))
    got = right(res[p]["fields"], t["fields"])
    score["routed"] += len(got)
    if res[p]["status"] == "ok" and len(got) < 6:
        wrong_ok.append((p, sorted(set(FIELDS) - set(got))))
n = len(truth) * len(FIELDS)
for k, v in score.items():
    print(f"field accuracy {k:<10} {v}/{n} = {v / n:.3f}")
print("accepted but wrong:", wrong_ok)
for k, v in cers.items():
    print(f"mean CER {k:<10} {statistics.mean(v):.3f}  clean r01-r07 {statistics.mean(v[:7]):.3f}"
          f"  hard r08-r18 {statistics.mean(v[7:18]):.3f}")
print("CER per receipt tesseract:", [round(x, 3) for x in cers["tesseract"]])
print("CER per receipt vision OCR:", [round(x, 3) for x in cers["vision OCR"]])

toks = {p: image_tokens(p) for p in truth}
print("image tokens:", min(toks.values()), "to", max(toks.values()), "r01:", toks["receipts/r01.png"])
all_model = sum(usd(toks[p] + PROMPT, OUT_TOK) for p in truth)
calls = [r["tries"][-1]["usage"] for r in res.values() if r["route"] == "vision model"]
routed = sum(usd(u["input_tokens"], u["output_tokens"]) for u in calls)
print(f"model calls: all-model {len(truth)}, routed {len(calls)}")
print(f"cost per receipt, all to the model: USD {all_model / len(truth):.6f}")
print(f"cost per receipt, OCR first:        USD {routed / len(truth):.6f}")
print(f"per 10,000 receipts: USD {all_model / len(truth) * 10000:.2f} vs USD {routed / len(truth) * 10000:.2f}")

ms = {}
for r in res.values(): ms.setdefault(r["route"], []).append(r["client_ms"])
for k, v in ms.items():
    print(f"latency {k:<12} median {statistics.median(v):.0f} ms  (n={len(v)}, range {min(v)}-{max(v)})")
json.dump({"field_accuracy": {k: round(v / n, 3) for k, v in score.items()},
  "accepted_but_wrong": wrong_ok, "mean_cer": {k: round(statistics.mean(v), 3) for k, v in cers.items()},
  "usd_per_receipt": {"all model": round(float(all_model / len(truth)), 6), "OCR first": round(float(routed / len(truth)), 6)},
  "median_ms": {k: statistics.median(v) for k, v in ms.items()}}, open("scores.json", "w"), indent=1)
print("note: the stub answers at once; a real model adds network and model time.")
