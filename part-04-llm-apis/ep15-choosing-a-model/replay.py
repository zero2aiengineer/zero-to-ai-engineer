"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "guess": [
  'a = (60*8.70 + 4*43.50) / 1e6  # Model A',
  'c = (60*0.62 + 4*3.10) / 1e6  # Model C',
  'round(a * 600_000), round(c * 600_000)',
  'round(418 / 30, 1)',
 ],
 "cheap-fail": [
  'from pantry import ask',
  'q = "What did the pantry cost in total?"',
  'ask(q, "model-c")',
  'round(3.20 + 1.10 + 4.50, 2)',
  'ask(q, "model-a")',
 ],
 "testset": [
  'import json',
  'f = open("tests.jsonl")',
  'TESTS = [json.loads(s) for s in f]',
  'len(TESTS)',
  'TESTS[6]["q"], TESTS[6]["want"]',
 ],
 "grade": [
  'from choose import grade',
  'grade("  12  ", "12")',
  'grade("Rice", "rice")',
  'grade("About 12.", "12")',
 ],
 "score": [
  'from choose import score, PRICES',
  'models = ["model-a", "model-b", "model-c"]',
  'for m in models: print(m, score(m))',
 ],
 "price": [
  'from pantry import send',
  'from choose import cost',
  'u = send(TESTS[0]["q"], "model-b").usage',
  'u.input_tokens, u.output_tokens',
  'cost("model-b", u)',
 ],
 "month": [
  'for m in PRICES: print(m, cost(m, u))',
  'N = 600_000   # calls a month',
  '{m: round(cost(m, u) * N) for m in PRICES}',
 ],
 "speed": [
  'from choose import secs',
  'for m in PRICES: print(m, secs(m))',
 ],
 "pick": [
  'from choose import measure, pick',
  'rows = [measure(m) for m in PRICES]',
  'pick(rows)',
  'pick(rows, bar=1.0)',
  'print(pick(rows, max_secs=0.3))',
 ],
 "table (check only)": [
  'for x in rows: print(x["model"], x["score"], x["usd"], round(x["usd"] * N), x["secs"])',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = con.push(line)
            if more:
                con.push("")
        print(">>> " + line + ("   [len %d]" % (len(line) + 4) if len(line) + 4 > 48 else ""))
        sys.stdout.write(buf.getvalue())
