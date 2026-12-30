"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
SCENES = {
 "batch": ['from lab import *', 'len(truth)', '[t["name"] for t in truth.values()][7:13]',
           'truth["receipts/r09.png"]["px"]', 'truth["receipts/r06.png"]["fields"]["total"]'],
 "ocr": ['text = tesseract("receipts/r01.png")', 'text.splitlines()[8:12]', 'f = parse(text)',
         'f["order_id"], f["total"]', 'f["items"]'],
 "validate": ['0.1 + 0.2', 'Decimal("0.1") + Decimal("0.2")', 't = tesseract("receipts/r03.png")',
              '[l for l in t.splitlines() if "Post" in l]', 'judge(parse(t))[1]'],
 "crosscheck": ['r, bad = judge(parse(tesseract("receipts/r20.png")))',
                'r.total, ORDERS["BK-1005"]["total_gbp"]', 'bad',
                'judge(parse(tesseract("receipts/r19.png")))[1]'],
 "fallback": ['out = scan("receipts/r03.png")', '[(t["route"], t["problems"]) for t in out["tries"]]',
              'out["status"]', 'res = json.load(open("results.json"))', 'Counter(r["route"] for r in res)'],
 "model": ['fields, usage = ask_model("receipts/r18.jpg")', 'fields["order_id"], fields["total"]',
           'usage.input_tokens, usage.output_tokens', 'judge(fields)[1]'],
 "endpoint": ['post("receipts/r14.jpg").json()["route"]', 'post("notes.txt").status_code', 'S = json.load(open("scores.json"))', 'S["median_ms"]'],
 "review": ['[q["file"] for q in queue()]', 'queue()[0]["problems"]', 'queue()[2]["problems"]'],
 "accuracy": ['S["field_accuracy"]', 'S["accepted_but_wrong"]', 'S["mean_cer"]'],
 "cost": ['image_tokens("receipts/r01.png")', 'image_tokens("receipts/r09.png")', 'S["usd_per_receipt"]'],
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
