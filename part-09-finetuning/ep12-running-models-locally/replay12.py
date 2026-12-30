"""Replay the film's >>> lines and print exactly what Python shows (stdout only; progress bars go to stderr)."""
import code, io, contextlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
LINES = ["import os", "from gen12 import *",
         "sum(p.numel() for p in model.parameters())", "model.dtype",
         'SYS = "You are Bookshop Helper."', 'Q = "Can I return a book?"',
         'msgs = [{"role": "system", "content": SYS},\n        {"role": "user", "content": Q}]',
         "print(tok.apply_chat_template(msgs,\n    tokenize=False, add_generation_prompt=True))",
         'Q = "Can I return a book I bought 3 weeks ago?"',
         "a = ask(Q, do_sample=False)", "a[:40]", "a == ask(Q, do_sample=False)",
         "S = dict(do_sample=True, temperature=0.7,\n         top_p=0.9)",
         "set_seed(1); ask(Q, **S)[:40]", "set_seed(2); ask(Q, **S)[:40]", "set_seed(1); ask(Q, **S)[:40]",
         "n = sum(p.numel() for p in model.parameters())",
         "round(n * 4 / 1e6), round(n * 2 / 1e6)", "round(7e9 * 2 / 1e9)   # made-up 7B, bf16"]
con = code.InteractiveConsole()
for l in LINES:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        for i, part in enumerate(l.split("\n")): con.push(part)
        if "\n" in l: con.push("")
    first, *rest = l.split("\n")
    print(">>> " + first); [print("... " + r) for r in rest]
    print(buf.getvalue(), end="")
