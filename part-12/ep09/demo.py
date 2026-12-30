"""Small helpers for the REPL lines in Capstone #9. Each runs the project's real code or reads a file a
real run wrote (run.sh runs ../project3/run.sh first). Servers started here are stopped before return."""
import asyncio, contextlib, io, json, pathlib, re, sys
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project3"
sys.path.insert(0, str(PROJECT))
import yaml
from research.agent_eval import run_all, RESULTS
from research.evals import load_evalset
from research.score import grade, ok
from research import planner, view, gate as G, holdout as H


def step(q):
    """The planner's first reply to a question it has never seen (example reply, not a model)."""
    return planner.step(q, [], [])


def dev():
    """Run the frozen planner on the 20 DEV tasks (the set it was built on): (passed, tasks)."""
    rows = load_evalset()
    res = asyncio.run(run_all(rows, brain=planner.reply, traces="demo_traces.jsonl"))
    (RESULTS / "demo_traces.jsonl").unlink()
    return sum(ok(grade(r, x)) for r, x in zip(rows, res)), len(rows)


def scores(name="holdout"):
    return json.loads((RESULTS / f"{name}.json").read_text())


def failed(name="holdout"):
    return [x["id"] for x in scores(name)["per_task"] if not x["passed"]]


def tree(tid, path="holdout_traces.jsonl"):
    view.show(view.load(RESULTS / path), tid)


def review():
    """The classes from results/trace_review.yaml, one line per failure."""
    r = yaml.safe_load((RESULTS / "trace_review.yaml").read_text())
    for x in r["reviewed"] + r["not_reviewed_in_detail"]:
        print(f"{x['task']}  {x['class']}")


def smol():
    s = scores("smol")
    return s["scores"]["passed"], s["scores"]["tasks"]


def smol_reply(tid, lines=4):
    """First lines of the local model's raw reply at step 0 of one task (results/smol.json)."""
    s = scores("smol")
    q = next(r["q"] for r in H.load() if r["id"] == tid)[:60]
    raw = next(u["raw"] for u in s["raw_replies"] if u["q"] == q and u["step"] == 0)
    print("\n".join(raw.splitlines()[:lines]))


def inject(name="injection"):
    for x in scores(name)["per_case"]:
        print(f"{x['id']} {'pass' if x['passed'] else 'FAIL'}  {x['category'].split(':')[0]:<9} {', '.join(x['fails']) or 'ok'}")


def _short(lines):
    """Gate lines that did not simply PASS (fixed columns of research/gate.py), then the verdict."""
    for l in lines:
        if l.startswith("GATE"):
            print(": ".join(l.split(" (")[0].split(": ")[:2]))
            if "model gate on HOLD" in l:
                print("model gate: HOLD (needs a real model)")
            continue
        verdict = l.split()[-1]
        if verdict != "PASS":
            print(f"{l[:34].strip():<26}{l[34:54].strip():<20}{verdict}")


def gate_run1():
    _short((RESULTS / "gate_run1.out").read_text().splitlines())


def gate():
    """Run the release gate for real; show the lines that did not simply PASS, then the verdict."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = G.main()
    _short(buf.getvalue().splitlines())
    return code
