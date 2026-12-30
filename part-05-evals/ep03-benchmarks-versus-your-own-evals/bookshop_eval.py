"""Our own Bookshop Helper eval (the 'whole' scene recap).
Replies are saved, hand-written example replies; the scoring is real."""
import json
CASES = "../shared/cases.jsonl"
cases = [json.loads(l) for l in open(CASES)]
def run(path):
    replies = json.load(open(path))
    return {c["id"]:
            c["must_include"] in replies[c["id"]]
            for c in cases}
def rate(path):
    ok = run(path)
    return f"{sum(ok.values())}/{len(ok)}"
if __name__ == "__main__":
    for m in ["a", "b"]:
        print(m, rate(f"replies_model_{m}.json"))
