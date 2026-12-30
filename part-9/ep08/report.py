"""Compare greedy replies before and after DPO with the rule-based checker. Usage: report.py before.json after.json"""
import sys, json
b = json.load(open(sys.argv[1])); a = json.load(open(sys.argv[2]))
w = sum(y["score"] > x["score"] for x, y in zip(b, a))
l = sum(y["score"] < x["score"] for x, y in zip(b, a))
for name, rs in (("before", b), ("after", a)):
    print(f"{name:7} pass all 4: {sum(r['score'] == 4 for r in rs):2} of 12   mean words {sum(r['words'] for r in rs)/12:.1f}")
print(f"wins {w}, ties {12 - w - l}, losses {l}   win rate {w/12:.2f}")
for k in b[0]["check"]:
    print(f"  {k:10} {sum(r['check'][k] for r in b):2} -> {sum(r['check'][k] for r in a):2}")
print(f"  key fact   {sum(r['has_fact'] for r in b):2} -> {sum(r['has_fact'] for r in a):2}")
