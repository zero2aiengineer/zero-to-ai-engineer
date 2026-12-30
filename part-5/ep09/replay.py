# Replays every REPL line shown in the video and prints what Python prints.
import code, io, contextlib, os
SETUP = '''
import json, math, re
from jsonschema import Draft202012Validator
from schema import SCHEMA
extra = json.load(open("replies_ep09.json"))
topics = extra["topics"]
long_c07 = extra["long_c07"]
replies = json.load(open("replies_v1.json"))
x = json.load(open("extractions_ep09.json"))
def items_sum(form):
    return sum(i["qty"] * i["price_gbp"]
               for i in form["items"])
def short(out, limit=120):
    return len(out.split()) < limit
P = r"\\b3( ?- ?| to )5 working days\\b"
BAN = r"\\b(yesterday|today|tomorrow)\\b"
'''
SCENES = {
 "exact": ['gold = "returns"', 'topics["c02"] == gold', 'topics["c02"]', 'topics["c02"].strip().lower() == gold'],
 "regex": ['bool(re.search(P, "3-5 working days"))', 'bool(re.search(P, "3 to 5 working days"))', 'bool(re.search(P, "3-15 working days"))', '"3-5 working days" in "3 to 5 working days"'],
 "mustnot": ['[k for k in replies\n if re.search(BAN, replies[k])]', 'replies["c10"]'],
 "parse": ['form = json.loads(x["x1"])', 'form["subtotal_gbp"]', 'json.loads(x["x2"])'],
 "errors": ['form1 = json.loads(x["x1"])', 'form3 = json.loads(x["x3"])', 'v = Draft202012Validator(SCHEMA)', 'v.is_valid(form1)', 'for e in v.iter_errors(form3):\n    print(e.message)\n'],
 "floats": ['0.1 + 0.1 + 0.1 == 0.3', 'items_sum(form1)', 'items_sum(form1) == form1["subtotal_gbp"]', 'math.isclose(items_sum(form1), 14.28,\n             abs_tol=0.005)'],
 "tol": ['form4 = json.loads(x["x4"])', 's = items_sum(form4)', 't4 = form4["subtotal_gbp"]', 't4', 'math.isclose(s, t4, abs_tol=0.005)', 'math.isclose(s, t4, rel_tol=0.05)'],
 "length": ['len(long_c07.split())', 'short(long_c07)', 'short(replies["c07"])', 'len(replies["c07"].split())'],
 "hook": ['"two" * 5.49'],
}
con = code.InteractiveConsole()

exec(SETUP, con.locals)
for name, lines in SCENES.items():
    print(f"=== {name}")
    for src in lines:
        print(">>> " + src.replace("\n", "\n... "))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(src) if "\n" not in src else [con.push(l) for l in src.split("\n")] and con.push("")
        print(buf.getvalue().replace(os.path.expanduser("~"), "~"), end="")
