"""python -m support.gate [results/heldout.json]: the release gate. Compares the measured numbers with
every target in plan/metrics.yaml and exits 1 if any target is missed or not measured, so a script
or CI job stops the release."""
import json, pathlib, sys
from .pages import PROJECT
from .plan import targets


def gate(path=PROJECT / "results" / "heldout.json"):
    got, ok = json.loads(pathlib.Path(path).read_text()), True
    for k, goal in targets().items():
        v = got.get(k)
        sign, lim = (">=", goal["min"]) if "min" in goal else ("<=", goal["max"])
        hit = v is not None and (v >= lim if sign == ">=" else v <= lim)
        ok &= hit
        print(f"{k:17} {v!s:7} {sign} {lim:<6} {'pass' if hit else 'FAIL'}")
    print("RELEASE: go" if ok else "RELEASE: blocked")
    return ok


if __name__ == "__main__":
    sys.exit(0 if gate(*sys.argv[1:]) else 1)
