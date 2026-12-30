"""Replay every REPL line shown in the film and print exactly what Python prints (See and Hear #12)."""
import code, contextlib, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SETUP = ["import json, jiwer", "from fields import exact, gbp, iso_date, words",
         "from checks import problems, ORDERS", "from wer import SAID, transcribe, norm",
         "from sklearn.metrics import confusion_matrix",
         "model = json.load(open('model_out.json'))",
         "from fields import FIELDS, normalised, truth_fields, model_fields",
         "truth = json.load(open('truth.json'))",
         "wrong = [not all(normalised(f, model_fields(model[n])[f], truth_fields(truth[n])[f]) for f in FIELDS) for n in model]",
         "flag = [bool(problems(model[n])) for n in model]"]
SHOWN = ['exact("£38.98", 38.98)', 'exact("05/11/2026", "2026-11-05")',
         'exact("MADE-UP BOOKS", "Made-Up Books")',
         'gbp("£38.98") == gbp(38.98)', 'iso_date("05/11/2026")', 'words("MADE-UP BOOKS, YORK")',
         'ref = SAID["v2.wav"]', 'hyp = transcribe("voice/v2.wav")', 'hyp',
         'round(jiwer.wer(norm(ref), norm(hyp)), 3)', '"BK-1170" in ORDERS',
         'problems(model["r29.png"])', 'problems(model["r24.png"])', 'problems(model["r22.png"])',
         'confusion_matrix(wrong, flag)']
con = code.InteractiveConsole()
for line in SETUP:
    con.push(line)
for line in SHOWN:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        con.push(line)
    print(">>> " + line)
    if buf.getvalue():
        print(buf.getvalue(), end="")
