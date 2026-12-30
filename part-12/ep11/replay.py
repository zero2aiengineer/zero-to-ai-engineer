"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Lines joined with \\n are one multi-line entry. The stub and the router start on free 127.0.0.1 ports and
are stopped at the end. Large-model replies are hand-written example replies (local stub)."""
import code, io, sys, contextlib, os, pathlib
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project4"
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SCENES = {
 "labels": ["from distil.students import *",
            "X, Y, G = training_set('teacher')",
            "_, Ys, _ = training_set('shop'); L = LABELS",
            "len(X), sum(a != b for a, b in zip(Y, Ys))",
            "for x, a, b in zip(X, Y, Ys):\n    if a != b: print(x[:26], L[a], L[b])"],
 "traina": ["embed(['Is BK-1007 on its way?']).shape",
            "a, la, sa = train_a(X, Y)",
            "trainable(a), round(la[0], 3), round(la[-1], 3)",
            "f'{sa:.2f} s'"],
 "trainb": ["b, lb, sb = train_b(X, Y)",
            "trainable(b), round(lb[0], 3), round(lb[-1], 3)",
            "f'{sb:.1f} s'"],
 "loss": ["[round(la[i], 3) for i in range(0, 300, 15)]",
          "[round(x, 3) for x in lb]"],
 "oof": ["oofs = {k: oof(k, X, Y, G) for k in 'AB'}",
         "score(oofs['A'], Y), score(oofs['B'], Y)",
         "choose(oofs, Y)"],
 "thresh": ["P = oofs['A']",
            "for r in thresholds(P, Y, [.6, .8, .9, .95]):\n    print(r['th'], r['fallback'], r['agree'])",
            "pick, met = pick_threshold(P, Y)",
            "pick['th'], pick['fallback'], pick['agree'], met"],
 "api": ["import os; from distil import stub",
         "from distil.serve import *; from distil.build import *",
         "save_router('A', a, pick['th'])",
         "s_srv, s_url = stub.start()",
         "os.environ['ANTHROPIC_BASE_URL'] = s_url",
         "api, url = serve(make_app(*load_router()))",
         "post = client(url)",
         "post('Is BK-1007 on its way?')[1]",
         "post('Please stop the marketing newsletters')[1]",
         "post('')[0]"],
 "latency": ["lat = latency(post)"],
 "scores": ["a_shop = train_a(*training_set('shop')[:2])[0]",
            "rows = compare(a, b, a_shop)"],
 "system": ["sysr = system(post)"],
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
con.push("api.should_exit = True; s_srv.shutdown(); s_srv.server_close()")
con.push("import time; time.sleep(0.5)")
