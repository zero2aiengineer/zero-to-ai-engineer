"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, contextlib

SCENES = {
 "bill": [
  'from agent22 import *',
  'G',
  'a, bad = run(G, plug=20)',
  'bad.calls, bad.tokens()',
  'round(bad.usd, 2)',
 ],
 "grow": [
  'per_call(G, plug=6)',
  'per_call(Q)',
 ],
 "day": [
  'Q',
  'a, t = run(Q)',
  'a',
  'round(t.usd, 4)',
  'round(bad.usd / t.usd)',
  'cost(t, 2000)',
 ],
 "usage": [
  'r = first(Q)',
  'r.usage.input_tokens',
  'r.usage.output_tokens',
  'r.usage.cache_read_input_tokens',
 ],
 "cost": [
  't = Tally(); t.add(r); t',
  'a, t = run(Q); t',
 ],
 "step-cap": [
  'a, t = run(G, max_steps=6)',
  'a',
  't',
 ],
 "token-cap": [
  'a, t = run(G, max_tokens=10_000)',
  'a',
  't.calls, t.tokens()',
 ],
 "route": [
  'route(EASY), route(Q)',
  'round(run(EASY)[1].usd, 4)',
  'round(run(EASY, model=route(EASY))[1].usd, 4)',
 ],
 "cache": [
  'a, t = run(Q, cache=True)',
  't.write, t.read, round(t.usd, 4)',
  'a, t = run(Q, cache=True)',
  't.write, t.read, round(t.usd, 4)',
 ],
 "cache-cost": [
  'WRITE, READ',
  '3 * 1210',
  '1210 * WRITE + 2 * 1210 * READ',
  '3 * 1210 * READ',
 ],
 "trim": [
  'E',
  'len(json.dumps(search_help(E)))',
  'len(json.dumps(search_help_trim(E)))',
  'run(G, plug=20, funcs=TRIM)[1].tokens()',
 ],
 "savings": [
  'sum(MIX.values())',
  'day()',
  'day(lean=True)',
 ],
}

con = code.InteractiveConsole(globals())
for name, lines in SCENES.items():
    print(f"===== {name}")
    for src in lines:
        print(">>> " + src.replace("\n", "\n... "))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for ln in src.split("\n"):
                more = con.push(ln)
            if more:
                con.push("")
        print(buf.getvalue(), end="")
