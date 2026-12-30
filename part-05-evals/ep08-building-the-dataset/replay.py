"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "counts": ['import json',
   'from collections import Counter',
   'cases = [json.loads(l) for l in open("cases.jsonl")]',
   'Counter(c["type"] for c in cases)'],
 "gap": ['log = [json.loads(l)\n       for l in open("logs.jsonl")]',
   'len(log)',
   'seen = {c["type"] for c in cases}',
   'missed = [m for m in log\n          if m["type"] not in seen]',
   'len(missed), len(missed) / len(log)'],
 "invented": ['log[45]["text"]', '[c for c in cases if c["type"] == "address"]'],
 "logs": ['log[10]["text"]', 'log[51]["text"]', 'log[51]["type"]'],
 "sample": ['import random', 'picked = random.Random(8).sample(log, 20)',
   '[m["id"] for m in picked[:4]]', 'picked == random.Random(8).sample(log, 20)'],
 "count": ['n = Counter(m["type"] for m in picked)',
   'n["delivery"], n["address"], n["payment"]',
   'types = sorted({m["type"] for m in log})',
   '{t: n[t] for t in types if n[t] < 3}'],
 "dims": ['from itertools import product',
   'topic = ["address", "payment"]',
   'stage = ["before dispatch", "after dispatch"]',
   'tone = ["calm", "angry"]',
   'combos = list(product(topic, stage, tone))',
   'len(combos)', 'combos[3]'],
 "synth": [  # first two lines run off screen; the card says "# loaded: real + hard + synthetic"
'load = lambda p: [json.loads(l) for l in open(p)]',
   'dataset = (load("real.jsonl") + load("hard.jsonl")\n           + load("synthetic.jsonl"))',
   'len(dataset)',
   'Counter(c["source"] for c in dataset)'],
 "split": ['rows = dataset[:]', 'random.Random(8).shuffle(rows)',
   'cut = round(len(rows) * 0.7)',
   'dev, held_out = rows[:cut], rows[cut:]',
   'len(dev), len(held_out)',
   'sorted({c["type"] for c in held_out})'],
 "strata": ['dev, held_out = [], []',
   'for t in types:\n    group = [c for c in rows if c["type"] == t]\n    cut = round(len(group) * 0.7)\n    dev += group[:cut]\n    held_out += group[cut:]\n',
   'len(dev), len(held_out)',
   'sorted({c["type"] for c in held_out}) == types',
   'len({c["id"] for c in dev + held_out})'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
