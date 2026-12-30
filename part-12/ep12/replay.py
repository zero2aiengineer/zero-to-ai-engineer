"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Lines joined with \\n are one multi-line entry. Every server (the stub, the router) starts on a free
127.0.0.1 port inside evaluate()/running() and is stopped before the call returns. Large-model replies are
hand-written example replies (local stub). Run after ../project4/run.sh (needs results/ and models/v1)."""
import code, io, sys, contextlib, os, pathlib
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project4"
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SCENES = {
 "newset": ["from distil.evaluate import *",
            "from distil.fresh import NEW, check_new",
            "c = check_new(); c['overlap'], c['sha256_12']",
            "e1 = evaluate(V1, 'v1')",
            "show('new', e1['new'])",
            "e1['new']['by_style']"],
 "drift": ["P, Y = oof_v1()",
           "d = drift_of(e1, P, Y)",
           "d['chi2'], d['p'], d['cells_expected_under_5']",
           "d['low_train'], d['low_new'], d['ks_p']",
           "d['alerts']"],
 "attempt": ["extra = slice_labels()",
             "len(extra)",
             "sum(r['teacher'] != r['shop'] for r in extra)",
             "head, pick, met, info = retrain(extra)",
             "info['n'], pick['th'], pick['fallback'], met",
             "save_router('A', head, pick['th'], to=V2)"],
 "after": ["e2 = evaluate(V2, 'v2')",
           "for s in ('test', 'hard', 'new'):\n    show(s, e2[s])"],
 "cost": ["bill(e1['new']['fallback'])",
          "bill(e2['new']['fallback'])"],
 "latency": ["ev = json.load(open(RESULTS / 'eval.json'))",
             "for k, v in ev['v2']['latency_ms'].items():\n    print(k, v)"],
 "gate": ["from distil import gate",
          "gate.main(['v2'])"],
 "change": ["gate.verdict('v1', 'v2')",
            "gate.verdict('v2', 'v2')",
            "gate.wilson(9, 42)"],
 "rollback": ["with running(V2, mode='large_only') as post:\n    rb = score(post, NEW)",
              "show('new', rb)"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
