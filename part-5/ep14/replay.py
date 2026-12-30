"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "stakes": ['old_first = "ABBAAABABA"', 'new_first = "AAAAABAAAA"',
   'old_first.count("A")', 'new_first.count("A")'],
 "pairwise": ['import json',
   'pairs = json.load(open("pairs_ep14.json"))',
   'def pair_prompt(q, first, second):\n    return (f"Question: {q}\\n"\n            f"Reply A: {first}\\n"\n            f"Reply B: {second}\\n"\n            "Which reply helps the customer more?"\n            " Answer A, B or tie.")\n',
   'q = "How long does UK delivery take?"', 'c = pairs["c01"]',
   'p = pair_prompt(q, c["old"], c["new"])',
   'p.splitlines()[1]'],
 "position": ['sum(x != y for x, y\n    in zip(old_first, new_first))'],
 "swap": ['def winner(old_first, new_first):\n    a = {"A": "old", "B": "new"}[old_first]\n    b = {"A": "new", "B": "old"}[new_first]\n    return a if a == b else "tie"\n',
   'winner("B", "A")', 'winner("A", "A")'],
 "winrate": ['from collections import Counter',
   'res = [winner(x, y) for x, y in\n       zip(old_first, new_first)]',
   'Counter(res)', 'won, lost = res.count("new"), res.count("old")', 'won / (won + lost)'],
 "padded": ['plain = pairs["c09"]["new"]', 'padded = pairs["c09_padded"]',
   'len(plain.split()), len(padded.split())',
   'def too_long(win, lose):\n    a, b = len(win.split()), len(lose.split())\n    return a > 1.5 * b\n',
   'too_long(padded, plain)', 'c01 = pairs["c01"]', 'too_long(c01["new"], c01["old"])'],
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
