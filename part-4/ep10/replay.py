"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "bill": [
  'per_call = 0.00018',
  'per_call * 50',
  'round(per_call * 600_000, 2)',
 ],
 "chatty": [
  'from pantry import *',
  'r = send("How many eggs are there?")',
  'r.usage.output_tokens',
  'r2 = send("Tell me all about my eggs.")',
  'r2.usage.output_tokens',
  'round(cost(r2.usage) / cost(r.usage), 1)',
 ],
 "token": [
  'import tiktoken',
  'enc = tiktoken.get_encoding("o200k_base")',
  'ids = enc.encode("eggs 12 USD 3.20")',
  '[enc.decode([i]) for i in ids]',
  'len(ids)',
  '[enc.decode([i]) for i in enc.encode("Pantry Chat")]',
 ],
 "count": [
  'len(enc.encode(PANTRY))',
  'len(PANTRY)',
  'len(PANTRY)   # characters',
  'len(PANTRY) / 4   # ~4 per token',
  'q = PANTRY + "\\n\\n" + "How many eggs are there?"',
  'len(enc.encode(SYSTEM)) + len(enc.encode(q))',
  'hasattr(client.messages, "count_tokens")',
 ],
 "usage": [
  'r = send("How many eggs are there?")',
  'r.content[0].text',
  'r.usage.input_tokens',
  'r.usage.output_tokens',
 ],
 "price": [
  'IN, OUT',
  'IN / 1_000_000',
  '60 * IN / 1_000_000',
 ],
 "out-more": [
  '1000 * IN / 1_000_000',
  '1000 * OUT / 1_000_000',
 ],
 "cost": [
  'cost(r.usage)',
  'cost(r2.usage)',
 ],
 "estimate": [
  'monthly(cost(r.usage), 20_000)',
  'monthly(cost(r2.usage), 20_000)',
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
