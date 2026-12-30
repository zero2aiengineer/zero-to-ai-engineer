"""Replays the REPL lines shown on screen and prints what Python prints."""
import code, io, contextlib, sys
sys.path.insert(0, ".")
LINES = {
 "pick": ['BOARD = {"Model A": 88.0, "Model B": 84.0}', 'max(BOARD, key=BOARD.get)'],
 "flip": ["from bookshop_eval import *", 'rate("replies_model_a.json")', 'rate("replies_model_b.json")'],
 "bench": ["from bench_item import *", 'score("carbon dioxide")', 'score("It is carbon dioxide.")'],
 "board": ["from made_up_board import *", 'sorted(BOARD, key=BOARD.get, reverse=True)'],
 "memo": ["from memoriser import *", "[memoriser(q) for q in TEST]", "[memoriser(q) for q in NEW]"],
 "overlap": ["from overlap import *", '[c["id"] for c in cases', '    if leaked(c["question"], EXAMPLES)]', ''],
 "own": ["from bookshop_eval import *", "len(cases)", 'cases[1]["question"]', 'cases[1]["must_include"]'],
 "compare": ["from bookshop_eval import *", 'a = run("replies_model_a.json")', '[k for k, ok in a.items() if not ok]',
             'b = run("replies_model_b.json")', '[k for k, ok in b.items() if not ok]'],
}
for k, lines in LINES.items():
    print("##", k)
    con = code.InteractiveConsole()
    for l in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(l)
        print(">>>", l); print(buf.getvalue(), end="")
