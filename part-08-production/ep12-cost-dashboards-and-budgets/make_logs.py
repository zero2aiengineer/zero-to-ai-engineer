"""Write a week of MADE-UP request logs (2026-12-17 to 2026-12-23) to logs.db.
Generated, not real traffic. Usage numbers are example values.
On 2026-12-20 the 'recommend' feature moves from prompt rec-v1 to rec-v2,
which pastes the whole stock list into every request and asks for reasons."""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from costs import connect

random.seed(12)
DAYS = [f"2026-12-{d}" for d in range(17, 24)]
CUSTOMERS = ["C001", "C002", "C003", "C004"]
WEIGHTS = [3, 2, 4, 1]
# feature: (requests per day, usage means)
SHAPE = {
    "order-v1": dict(inp=600, out=80, cw=0, cr=0),
    "help-v2": dict(inp=300, out=150, cw=0, cr=1800),
    "rec-v1": dict(inp=900, out=200, cw=0, cr=0),
    "rec-v2": dict(inp=4500, out=480, cw=0, cr=0),
}
PER_DAY = {"order": 120, "help": 100, "recommend": 80}


def jitter(x):
    return max(0, int(random.gauss(x, x * 0.1))) if x else 0


def main(path="logs.db"):
    db = connect(path)
    db.execute("DELETE FROM calls")
    n = 0
    for day in DAYS:
        for feature, k in PER_DAY.items():
            if feature == "order":
                v = "order-v1"
            elif feature == "help":
                v = "help-v2"
            else:
                v = "rec-v2" if day >= "2026-12-20" else "rec-v1"
            for _ in range(jitter(k)):
                s = SHAPE[v]
                n += 1
                h, m = random.randint(8, 21), random.randint(0, 59)
                db.execute("INSERT INTO calls VALUES (?,?,?,?,?,?,?,?,?)", (
                    f"{day}T{h:02d}:{m:02d}:00", f"req_made_up_{n:05d}",
                    random.choices(CUSTOMERS, WEIGHTS)[0], feature, v,
                    jitter(s["inp"]), jitter(s["out"]),
                    jitter(s["cw"]), jitter(s["cr"])))
    db.commit()
    print(n, "made-up rows written to", path)


if __name__ == "__main__":
    main(*sys.argv[1:])
