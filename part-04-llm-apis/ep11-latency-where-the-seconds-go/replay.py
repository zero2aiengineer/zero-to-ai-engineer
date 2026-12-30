"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "wait": [
  'from pantry import ask, send, timed',
  'import time',
  't0 = time.perf_counter()',
  'reply = ask("Plan a week of meals.")',
  'round(time.perf_counter() - t0, 1)',
  'len(reply.split())',
 ],
 "ttft": [
  't = timed("Plan a week of meals.")',
  'round(t.ttft, 1)',
 ],
 "tps": [
  't.out',
  'round(t.gen, 1)',
  'round((t.out - 1) / t.gen)',
  'round(t.total, 1)',
 ],
 "math": [
  'def wait(out): return 0.5 + out / 50',
  '',
  'wait(40)',
  'wait(400)',
 ],
 "shorter": [
  'q = "Plan a week of meals. In 3 sentences."',
  't2 = timed(q)',
  't2.out',
  'round(t2.total, 1)',
 ],
 "maxtok": [
  'p = "Plan a week of meals."',
  'r = send(p, max_tokens=8)',
  'r.stop_reason',
  'r.content[0].text',
 ],
 "stream": [
  'round(t.ttft, 1), round(t.total, 1)',
 ],
 "measure": [
  'import statistics as st',
  'runs = [1.2] * 18 + [1.3, 4.9]',
  'round(st.mean(runs), 2)',
  'st.median(runs)',
  'round(st.quantiles(runs, n=20)[-1], 2)',
  'max(runs)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
