"""Replays every REPL line shown on screen through code.InteractiveConsole."""
import code, io, contextlib, sys
con = code.InteractiveConsole(); buf = []
for line in open(sys.argv[1]).read().splitlines():
    if line.startswith('#'):
        print("=====" + line[1:]); continue
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        more = con.push(line)
    print(("... " if buf else ">>> ") + line if line else "...")
    buf = [1] if more else []
    if out.getvalue(): print(out.getvalue(), end="")
