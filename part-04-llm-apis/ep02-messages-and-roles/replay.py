"""Replay REPL lines through code.InteractiveConsole and print exactly what a >>> session shows."""
import code, contextlib, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(sys.argv[1]).read().splitlines()
con = code.InteractiveConsole({"__name__": "__main__"})
for line in src:
    if not line.strip():
        continue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        con.push(line)
    print(">>> " + line)
    out = buf.getvalue()
    if out:
        print(out, end="")
