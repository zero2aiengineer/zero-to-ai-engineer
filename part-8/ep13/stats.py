"""Percentiles by nearest rank: sort, then take the value at rank ceil(p% of n)."""
import json, math


def pct(xs, p):              # nearest rank
    s = sorted(xs)
    i = math.ceil(p / 100 * len(s)) - 1
    return round(s[i], 2)


def load(name, key="total"):
    return [r[key] for r in json.load(open(f"{name}.json"))]
