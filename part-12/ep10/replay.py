"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Lines joined with \\n are one multi-line entry. The stub starts on 127.0.0.1 and is stopped at the end."""
import code, io, sys, contextlib, os, pathlib
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project4"
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SCENES = {
 "problem": ["from distil import *",
             "r = request('Has BK-1004 shipped yet?')",
             "list(r)",
             "m = r['messages'][0]['content']",
             "count(r['system']), count(m)"],
 "targets": ["targets()"],
 "split": ["d = data_summary()",
           "d['rows'], d['exact_unique'], d['normalised']",
           "d['templates'], d['train'], d['test'], d['hard']",
           "d['templates_in_both'], d['hard_seen']"],
 "labels": ["srv, base = stub.start()",
            "r = teacher.route('Do you ship to Spain?', base)",
            "r['reply']",
            "res = run_all(base)",
            "teacher_vs_labels(res)"],
 "mistakes": ["for t, g, p in wrong(res, 'train')[:4]:\n    print(t[:27], g, '→', p)",
              "parse('{\"label\": \"shipping\"}') is None"],
 "models": ["rows = candidates()"],
 "fallback": ["check_fallback()",
              "bad = load('fallback.yaml')",
              "bad['threshold']['pick_on'] = 'the hard set'",
              "check_fallback(bad)"],
 "risks": ["linked()"],
 "baseline": ["acc = accuracy(res)",
              "for t, g, p in wrong(res, 'hard'):\n    print(t[:27], g, '→', p)"],
 "bill": ["tok = tokens(res)",
          "bill(tok['in_mean'], tok['out_mean'])"],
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
con.push("srv.shutdown(); srv.server_close()")
