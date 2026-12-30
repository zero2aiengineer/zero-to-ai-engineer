"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("===== laptop")
print('$ python helper.py "Where is BK-1003?"')
print(subprocess.run([sys.executable, "-I", "helper.py", "Where is BK-1003?"],
                     capture_output=True, text=True).stdout, end="")

SCENES = {
 "crowd": ['from lab import *', 'start("plain")',
           'rows = sorted(burst(5), key=lambda r: r["s"])',
           'show(rows)', 'stop()'],
 "serve": ['start("plain")', 'r = one("u01", "Where is BK-1003?")',
           'r["status"], r["s"]', 'r["answer"]  # example reply', 'stop()'],
 "queue": ['start("threads")', 'rows = burst(5)',
           'show(rows)', 'stop()'],
 "latency": ['start("threads")', 'rows = burst(20)',
             's = sorted(r["s"] for r in rows)', 's[:3], s[-3:]', 'stats(s)'],
 "errors": ['[r["user"] for r in rows if r["status"] != 200]',
            'rows[4]["answer"]', 'errors()  # last line of each traceback',
            'attempts()["u05"], attempts()["u18"]', 'attempts()["u01"]', 'stop()'],
 "blind": ['for line in access()[:3]: print(line)', 'len(access())'],
 "logs": ['start("threads", logs=True); rows = burst(20)',
          'for l in slowest(4): print(*l.values())', 'stop()'],
 "cost": ['tin = sum(l.get("tin", 0) for l in logs())',
          'tout = sum(l.get("tout", 0) for l in logs())', 'tin, tout',
          'usd = (tin * 1.80 + tout * 9.00) / 1e6  # made-up',
          'round(usd, 4), round(usd / 18 * 1000, 2)'],
 "extra (not on screen)": ['summary(rows)', 'for l in logs(): print(l)',
          'print(open("../shared/help/delivery-international.md").read())'],
}

con = code.InteractiveConsole({"statistics": __import__("statistics")})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
con.push("stop()")
