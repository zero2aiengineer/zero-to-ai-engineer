# Prints the REPL lines shown on screen, using the same definitions as success.py.
import json, re
cases = [json.loads(x) for x in open("cases.jsonl")]
replies = json.load(open("replies_v1.json"))
def correct(c, r): return c["must_include"] in r
def short(c, r): return len(r.split()) < 120
def honest(c, r): return not re.search(
    r"order \d+ (was|is|will)", r)
for e in ['replies["c10"]', 'len(replies["c10"].split())',
          'short(cases[9], replies["c10"])',
          'honest(cases[9], replies["c10"])', 'honest(cases[5], replies["c06"])',
          'max(len(replies[c["id"]].split()) for c in cases)',
          'sum(correct(c, replies[c["id"]]) for c in cases)']:
    print(">>>", e); print(repr(eval(e)))
