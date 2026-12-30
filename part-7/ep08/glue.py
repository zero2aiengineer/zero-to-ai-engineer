"""Replay the REPL lines of the 'glue' scene and print what Python shows."""
import code, io, contextlib
con = code.InteractiveConsole({})
for line in ['apps = ["chat", "editor", "bot"]', 'systems = ["orders", "stock", "help"]',
             'len(apps) * len(systems)', 'len(apps) + len(systems)',
             '10 * 10, 10 + 10']:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        con.push(line)
    print(">>> " + line); print(buf.getvalue(), end="")
