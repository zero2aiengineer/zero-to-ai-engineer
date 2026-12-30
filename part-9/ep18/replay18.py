"""Replay the film's >>> lines and print exactly what Python shows."""
import code, io, contextlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
LINES = ["from cost18 import *",
         "rent(1_000), rent(10_000_000)",
         "f'{busy(10_000_000):.1%}'",
         "api(10_000_000) / api(100_000)",
         "round(rent(1) / api_per_msg())",
         "round(MACHINE / MONTHS, 2)"]
con = code.InteractiveConsole()
for l in LINES:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf): con.push(l)
    print(">>> " + l); print(buf.getvalue(), end="")
