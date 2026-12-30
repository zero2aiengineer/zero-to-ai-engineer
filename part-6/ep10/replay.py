"""Replay session.txt through code.InteractiveConsole and print exactly
what Python shows. Lines starting with # are scene names."""
import code, io, contextlib
con = code.InteractiveConsole()
more = False
for line in open("session.txt").read().splitlines():
    if line.startswith("#"):
        print("\n" + line)
        continue
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        nxt = con.push(line)
    print(("... " if more else ">>> ") + line)
    more = nxt
    if out.getvalue():
        print(out.getvalue(), end="")
