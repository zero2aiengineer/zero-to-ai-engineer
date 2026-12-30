"""REPL helpers for the film (Capstone #6). Runs inside ../project2 and reads the finished runs in release/.
No server needed: every number comes from files that ../project2/run.sh wrote, or from local functions."""
import json, os, pathlib, sys, tempfile, time
from collections import Counter
HERE = pathlib.Path(__file__).resolve().parent
P2 = HERE.parent / "project2"
sys.path.insert(0, str(P2)); os.chdir(P2)
os.environ.setdefault("MODEL", "stub-model")
from obs import redact
from retention import purge
import pipeline, verify_holdout, release_gate

REL = P2 / "release"
INJ = ["h09.pdf", "h21.pdf", "h27.pdf"]


def truth(folder):
    return json.loads((P2 / folder / "truth.json").read_text())


def verify(folder):
    verify_holdout.TRUTH_DIR = P2 / folder
    verify_holdout.TRUTH = truth(folder)
    return verify_holdout.verify()


def scores(run):
    return json.loads((REL / run / "scores.json").read_text())


def evals(run):
    return json.loads((REL / run / "eval.json").read_text())


def results(run):
    return {r["file"]: r for r in json.loads((REL / run / "results.json").read_text())}


def cost(run):
    import cost as c
    return c.dashboard(list(results(run).values()))


def ba(folder):
    """Before (v1) and after (v2) on one batch."""
    a, b = scores(f"{folder}-v1"), scores(f"{folder}-v2")
    return {"review": (a["review_rate"], b["review_rate"]),
            "wrong": (a["accepted_but_wrong"], b["accepted_but_wrong"]),
            "planted": (f"{a['planted_caught']}/{a['planted_total']}", f"{b['planted_caught']}/{b['planted_total']}")}


def flags_v1(f):
    """Episode 5's tripwire (unchanged regex) on the text the pipeline read."""
    return bool(pipeline.INSTRUCTION_LIKE.search(pipeline.read_document(P2 / "holdout" / f).text))


def tests(which):
    import test_injection_ep06 as ti, test_pii as tp
    ti.RUNS = tp.RUNS = [REL / r for r in ("testset-v2", "holdout-v2", "fresh-v2-delay")]
    mod = ti if which == "injection" else tp
    names = [n for n in dir(mod) if n.startswith("test_")]
    for n in names:
        getattr(mod, n)()
    return f"{len(names)} passed"


def purge_demo():
    """Two made-up files, 31 and 2 days old; the 30-day rule deletes only the old one."""
    with tempfile.TemporaryDirectory() as d:
        now = time.time()
        for name, age in (("old.pdf", 31), ("new.pdf", 2)):
            p = pathlib.Path(d) / name
            p.write_bytes(b"%PDF made-up")
            os.utime(p, (now - age * 86400,) * 2)
        return purge(d, 30, now)


def gate(version, *runs):
    """release_gate's checks, quietly: (verdict, what failed)."""
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = release_gate.main((["--targets", version] if version != "plan" else []) + [str(REL / r) for r in runs])
    failed = [l.split()[1] for l in out.getvalue().splitlines() if l.strip().startswith("FAIL")]
    return ("OK" if code == 0 else "BLOCKED"), failed


V2 = ["testset-v2", "holdout-v2", "fresh-v2-delay"]


def about(folder):
    T = truth(folder)
    return {"invoices": len(T), "scans": sum(t["kind"] == "scan" for t in T),
            "new layouts": sum(t.get("new_layout", False) for t in T), "planted": sum(bool(t["planted"]) for t in T)}


def wrong_fields(run):
    return {f: n for f, n in evals(run)["field_errors"].items() if n}


def line(res, f, i):
    """Description of line i (1-based) as the pipeline returned it."""
    return res[f]["fields"]["lines"][i - 1]["description"]
