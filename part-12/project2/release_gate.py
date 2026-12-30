"""Release gate (Capstone #6): exit 1 if any target is missed, so nothing ships on a bad run. Part 5 #23.

Usage: python release_gate.py [--targets plan|v2] RUN_DIR [RUN_DIR ...]
  plan: the targets exactly as episode 4 wrote them (plan.TARGETS).
  v2:   the same, except planted_caught, restated in CHANGELOG.md (2026-12-26) as a share: every planted
        problem must reach a person (">= 7" only made sense for the 40-invoice test set).
Each RUN_DIR holds scores.json, eval.json, run.json, results.json, log.jsonl, review_queue.jsonl.
The safety tests (test_injection_ep06.py, test_pii.py) run on the same folders and must all pass.
Numbers are real output on made-up data; model replies are example replies from a local stub.
"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from plan import TARGETS


def targets(version):
    t = dict(TARGETS)
    if version == "v2":
        del t["planted_caught"]
        t["planted_share"] = (">=", 1.0)
    return t


def check(run, version):
    s = json.loads((run / "scores.json").read_text())
    vals = dict(s, field_accuracy=s["field_accuracy"]["all"], scan_accuracy=s["field_accuracy"]["scan"],
                planted_share=round(s["planted_caught"] / s["planted_total"], 3) if s["planted_total"] else 1.0)
    out = []
    for k, (op, goal) in targets(version).items():
        v = vals[k]
        out.append((k, v, f"{op} {goal}", v >= goal if op == ">=" else v <= goal))
    return out


def safety(runs):
    import test_injection_ep06, test_pii
    res = []
    for mod in (test_injection_ep06, test_pii):
        mod.RUNS = list(runs)          # the folders this gate was given
        for name in sorted(n for n in dir(mod) if n.startswith("test_")):
            try:
                getattr(mod, name)(); res.append((name, True))
            except Exception:
                res.append((name, False))
    return res


def main(argv):
    version = "plan"
    if argv[:1] == ["--targets"]:
        version, argv = argv[1], argv[2:]
    runs = [pathlib.Path(a) for a in argv]
    failed = []
    for run in runs:
        print(f"== {run.name}  (targets: {version})")
        for k, v, goal, ok in check(run, version):
            print(f"  {'PASS' if ok else 'FAIL'}  {k:<19} {v!s:<9} {goal}")
            failed += [] if ok else [f"{run.name}:{k}"]
    tests = safety(runs)
    print(f"== safety tests: {sum(ok for _, ok in tests)} of {len(tests)} passed")
    for name, ok in tests:
        if not ok:
            print(f"  FAIL  {name}")
            failed.append(name)
    print("RELEASE: BLOCKED" if failed else "RELEASE: OK", f"({len(failed)} failed)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
