"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Hidden waits between scenes let the stub's bucket
refill for real (time.sleep), as it would between bursts."""
import code, io, sys, contextlib, time

SCENES = {
 "rush": [
  'from helper import *',
  'srv = serve()',
  'from collections import Counter',
  'rs = rush("/ask/naive", 12)',
  'Counter(r.status_code for r in rs)',
  'next(r.json() for r in rs if r.status_code != 200)',
 ],
 "burst": [
  'from client import *',
  'codes = burst(12)',
  'Counter(codes)',
 ],
 "retry": [
  'try:\n    ask()\nexcept anthropic.RateLimitError as e:\n    err = e',
  'err.status_code',
  'err.body["error"]["type"]',
  'ra = err.response.headers["retry-after"]',
  'ra',
  'time.sleep(int(ra))',
  'ask()',
 ],
 "smooth": [
  'b = Bucket(rate=0.9, size=4)',
  't0 = time.monotonic()',
  'codes = []',
  'for i in range(12):\n    b.take()\n    codes.append(status())',
  'Counter(codes)',
  'round(time.monotonic() - t0, 1)',
 ],
 "workers": [
  'rs = rush("/ask", 16)',
  'w = waited(rs)',
  'w',
  'w[len(w) // 2], w[-1]',
 ],
 "full": [
  'Counter(r.status_code for r in rs)',
  'busy = [r for r in rs if r.status_code == 503]',
  'busy[0].json()',
  'busy[0].headers["retry-after"]',
 ],
}
PAUSE = {"burst": 6, "smooth": 6, "workers": 6}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    if name in PAUSE:
        time.sleep(PAUSE[name])
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            if "\n" in line or line.startswith("for "):
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
con.push("srv.should_exit = True")
time.sleep(0.5)
