import pandas as pd
df = pd.read_csv("results_ep19.csv")
def by(cols):
    g = df.groupby(cols).passed
    t = g.agg(["mean", "size"])
    p, n = t["mean"], t["size"]
    t["pm"] = 1.96 * (p * (1 - p) / n) ** 0.5
    t["small"] = n < 30
    return t.round(2)
print("all:", df.passed.mean(), "n =", len(df))
t = by(["lang", "type"])
print(t[t["mean"] < 0.75])
