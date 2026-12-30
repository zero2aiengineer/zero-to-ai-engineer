"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "stars": ['scores = [5, 2, 5, 5, 3, 4, 5, 4, 5, 2]', 'sum(scores) / len(scores)'],
 "scale": ['a = [5, 2, 5, 5, 3, 4, 5, 4, 5, 2]', 'b = [4, 3, 5, 4, 4, 4, 4, 3, 5, 3]',
   'sum(x == y for x, y in zip(a, b))', 'b.count(3)'],
 "average": ['v1 = [5, 2, 5, 5, 3, 4, 5, 4, 5, 2]', 'v2 = [5, 5, 2, 5, 5, 4, 5, 4, 5, 4]',
   'sum(v1) / 10, sum(v2) / 10', 'v1[2], v2[2]'],
 "binary": ['a = "PFPPFPPPPF"', 'b = "PFPPPPPPPF"', 'sum(x == y for x, y in zip(a, b))'],
 "onecheck": ['import json, re',
   'cases = [json.loads(line)\n         for line in open("cases.jsonl")]',
   'replies = json.load(open("replies_v1.json"))',
   'def no_status(c, r):\n    return not re.search(r"order \\d+ (is|was)", r)\n',
   'no_status(cases[9], replies["c10"])', 'no_status(cases[5], replies["c06"])'],
 "labels": ['human = "PFPPFPPPPF"', 'judge = "PFPPFPPPPP"',
   'sum(h == j for h, j in zip(human, judge))',
   'ids = [f"c{i:02}" for i in range(1, 11)]',
   '[i for i, h, j in zip(ids, human, judge)\n if h == "F" and j == "P"]',
   '[i for i, h, j in zip(ids, human, judge)\n if h == "P" and j == "F"]'],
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
