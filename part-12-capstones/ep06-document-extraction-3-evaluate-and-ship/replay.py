"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENES = {
 "tuned": ['from lab import *', 'S5 = scores("testset-v1")', 'S5["fields_right"], S5["review_rate"]',
           'S5["targets"]["review_rate"]'],
 "holdout": ['about("holdout")', 'v = verify("holdout")', 'v["values_checked"]', 'v["values_missing"], v["labels_agree"]'],
 "first": ['H1 = scores("holdout-v1")', 'H1["fields_right"], H1["review_rate"]', 'H1["accepted_but_wrong_files"]',
           'H1["planted_caught"], H1["planted_total"]', 'H1["model_calls_ok"]'],
 "perfield": ['wrong_fields("holdout-v1")', 'evals("holdout-v1")["slices"]', 'R1 = results("holdout-v1")',
              'R1["h29.pdf"]["fields"]["supplier"]'],
 "precision": ['Q = evals("holdout-v1")["review"]', 'Q["precision"], Q["recall"]',
               'Q["false_alarms"]', 'line(R1, "h16.pdf", 1)', 'Q["missed"]'],
 "attempt": ['ba("holdout")', 'ba("fresh")', 'evals("fresh-v2")["review_rate_95ci"]'],
 "inject": ['[f for f in INJ if flags_v1(f)]', 'results("holdout-v2")["h21.pdf"]["reasons"]', 'tests("injection")'],
 "pii": ['s = "Tel 07700 900456  rosa.quill@example.com"', 'redact(s)', 'purge_demo()', 'tests("pii")'],
 "cost": ['C = cost("fresh-v2-delay")', 'C["usd_per_doc"], C["share_needing_model"]', 'C["usd_per_month"]',
          'scores("fresh-v2-delay")["docs_per_minute"]'],
 "gate": ['v, failed = gate("plan", "holdout-v1")', 'v, len(failed)', 'failed[:3]', 'gate("v2", *V2)'],
}
con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
