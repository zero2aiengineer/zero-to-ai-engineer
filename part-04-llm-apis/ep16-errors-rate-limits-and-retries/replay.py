"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "crash": [
  'from pantry import *',
  'plan(429)  # stub: next reply is a 429',
  'ask("How many eggs?")',
 ],
 "naive": [
  'plan(400, 400, 400)',
  'for n in range(3):',
  '    try:',
  '        ask("How many eggs?")',
  '    except anthropic.APIStatusError as e:',
  '        print("try", n + 1, e.status_code)',
  '',
 ],
 "status": [
  'plan(429)',
  'try: ask("How many eggs?")',
  'except anthropic.APIStatusError as e: x = e',
  '',
  'x.status_code, x.body["error"]["type"]',
  'x.request_id',
  'type(x).__name__',
 ],
 "except": [
  'def safe_ask(q):',
  '    try:',
  '        return ask(q)',
  '    except anthropic.RateLimitError as e:',
  '        print("busy:", e.request_id)',
  '    except anthropic.APIStatusError as e:',
  '        print("failed:", e.status_code)',
  '',
  'plan(429); safe_ask("How many eggs?")',
  'plan(400); safe_ask("How many eggs?")',
 ],
 "retryable": [
  '[retryable(c) for c in (429, 529, 500)]',
  '[retryable(c) for c in (400, 401)]',
 ],
 "backoff": [
  '[backoff(n) for n in range(6)]',
  'import random; random.seed(7)',
  'j = [backoff(n) * random.uniform(0.5, 1)',
  '     for n in range(4)]',
  '',
  '[round(x, 2) for x in j]',
 ],
 "loop": [
  'plan(529, 529, 200)',
  'with_retries("How many eggs?")',
  'plan(400)',
  'with_retries("How many eggs?")',
 ],
 "retryafter": [
  'plan("429:2", 200)',
  'with_retries("How many eggs?")',
 ],
 "sdk": [
  'sdk = anthropic.Anthropic()',
  'sdk.max_retries',
  'plan(429, 529, 200)',
  'ask("How many eggs?", sdk)',
  'hits()',
  'plan(429, 429, 429, 429)',
  'ask("How many eggs?", sdk)',
  'hits()',
  'plan(400)',
  'ask("How many eggs?", sdk)',
  'hits()',
 ],
 "tune": [
  'c = anthropic.Anthropic(max_retries=5,',
  '                        timeout=20.0)',
  'c.max_retries, c.timeout',
  'sdk.timeout.read',
  'f = c.with_options(max_retries=0, timeout=1)',
  'plan("slow")',
  'ask("How many eggs?", f)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(("... " if line.startswith(" ") or line == "" or line.startswith("except") else ">>> ") + line)
        out = buf.getvalue()
        if "Traceback" in out:  # keep only the last line of a traceback
            out = "Traceback (most recent call last):\n  ...\n" + out.rstrip().splitlines()[-1] + "\n"
        sys.stdout.write(out)
