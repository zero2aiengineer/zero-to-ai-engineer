"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENES = {
 "demo": ['from lab import *', 'f = parse(read_text("testset/inv07.pdf")[0])',
          'f["net_total"], f["vat_total"], f["total"]',
          'parse(read_text("testset/inv01.pdf")[0])["supplier"]'],
 "users": ['USERS["bookkeeper"]', 'OUT_OF_SCOPE'],
 "schema": ['t = truth[9]["fields"]', 'Invoice.model_validate(t).total',
            'errors(dict(t, total="110,70"))', 'errors(dict(t, currency="£"))'],
 "metrics": ['list(TARGETS)', 'TARGETS["accepted_but_wrong"]', 'TARGETS["review_rate"]'],
 "budget": ['image_tokens(1100, 1556)', 'usd_per_doc()', 'round(usd_per_doc() * INVOICES_PER_MONTH, 2)'],
 "testset": ['Counter(t["kind"] for t in truth)', '[t["file"][3:5] for t in truth if t["planted"]]'],
 "verify": ['r = verify()', 'r["text_pdfs"], r["values_checked"]', 'r["values_missing"], r["scans_with_text"]',
            'r["labels_agree"]'],
 "risks": ['[r["risk"] for r in RISKS][:3]', 'sum(t["personal_data"] for t in truth)',
           'read_text("testset/inv36.pdf")[0].splitlines()[-1]'],
 "baseline": ['S = json.load(open("baseline_scores.json"))', 'S["fields_right"]', 'S["field_accuracy"]',
              'S["per_field"]["supplier"]'],
 "gap": ['S["accepted_but_wrong"], S["planted_caught"]', 'S["median_ms"]',
         '[k for k, v in check_targets(S).items() if not v[2]]'],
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
