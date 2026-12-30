"""Draw the made-up weekly sales chart (matplotlib) and save the numbers beside it."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import csv, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data import WEEKS, SALES
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=100)
w = 0.27
for i, (k, v) in enumerate(SALES.items()):
    ax.bar([x + (i - 1) * w for x in range(len(WEEKS))], v, w, label=k)
ax.set_xticks(range(len(WEEKS)), WEEKS); ax.set_ylabel("Books sold")
ax.set_title("Books sold per week (made-up shop data)"); ax.legend()
fig.tight_layout(); fig.savefig("sales.png", metadata={"Software": None})
with open("sales.csv", "w", newline="") as fh:
    c = csv.writer(fh); c.writerow(["week", *SALES])
    for i, wk in enumerate(WEEKS): c.writerow([wk, *(v[i] for v in SALES.values())])
print("sales.png and sales.csv")
