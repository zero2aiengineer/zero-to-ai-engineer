"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows (continuation prompts shown as '... ')."""
import code, io, sys, contextlib

SCENES = {
 "loop": [
  'n, secs = 100_000, 2.0',
  'round(n * secs / 3600, 1)   # hours',
 ],
 "half": [
  'per_call = 0.00018  # USD',
  'round(per_call * 100_000, 2)',
  'round(per_call * 100_000 * 0.5, 2)',
 ],
 "params": [
  'from pantry import req, QS, wait_for, client',
  'r = req(0, "How many eggs?")',
  'sorted(r["params"])',
 ],
 "customid": [
  'import re',
  'ok = re.compile(r"[A-Za-z0-9_-]{1,64}")',
  'bool(ok.fullmatch("q-0"))',
  'bool(ok.fullmatch("eggs?"))',
  'reqs = [req(i, q) for i, q in enumerate(QS)]',
  '[x["custom_id"] for x in reqs]',
 ],
 "create": [
  'batches = client.messages.batches',
  'batch = batches.create(requests=reqs)',
  'batch.id',
  'batch.processing_status',
  'batch.request_counts.processing',
 ],
 "poll": [
  'b = wait_for(batch.id, every=1)  # stub',
  'b.processing_status',
  'b.request_counts.succeeded',
 ],
 "results": [
  'for r in batches.results(b.id):',
  '    print(r.custom_id, r.result.type)',
  '',
 ],
 "match": [
  'answers, retry = {}, []',
  'for r in batches.results(b.id):',
  '    res = r.result',
  '    if res.type == "succeeded":',
  '        t = res.message.content[0].text',
  '        answers[r.custom_id] = t',
  '    else:',
  '        retry.append(r.custom_id)',
  '',
  'answers["q-0"]',
  'retry',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    more = False
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            nxt = con.push(line)
        print(("... " if more else ">>> ") + line)
        sys.stdout.write(buf.getvalue())
        more = nxt
