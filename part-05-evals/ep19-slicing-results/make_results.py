# Builds results_ep19.csv: 200 hand-designed EXAMPLE verdicts for Bookshop Helper (no model was called).
# Each row: one reply to one shared case (c01-c10) in one language, scored pass (1) or fail (0).
# Cell sizes and pass counts were chosen by hand so the average hides a weak slice (French returns).
import csv, random
CASES = {"delivery": ["c01", "c04", "c05", "c09"], "returns": ["c02", "c03", "c07", "c08"],
         "orders": ["c06", "c10"]}
HARD = {"delivery": ["c05", "c09", "c04", "c01"], "returns": ["c02", "c07", "c08", "c03"],
        "orders": ["c10", "c06"]}  # failures land on these cases first
CELLS = [  # (lang, type, n, passes)
    ("en", "delivery", 60, 57), ("en", "returns", 60, 52), ("en", "orders", 40, 36),
    ("fr", "delivery", 10, 9), ("fr", "returns", 12, 4), ("fr", "orders", 8, 7),
    ("de", "delivery", 4, 4), ("de", "returns", 3, 1), ("de", "orders", 3, 2)]
rows = []
for lang, typ, n, k in CELLS:
    cases = [CASES[typ][i % len(CASES[typ])] for i in range(n)]
    cases.sort(key=HARD[typ].index)
    rows += [{"case": c, "type": typ, "lang": lang, "passed": int(i >= n - k)} for i, c in enumerate(cases)]
random.Random(19).shuffle(rows)
with open("results_ep19.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["id", "case", "type", "lang", "passed"])
    w.writeheader()
    for i, r in enumerate(rows, 1):
        w.writerow({"id": f"r{i:03d}", **r})
print(len(rows), sum(r["passed"] for r in rows))
