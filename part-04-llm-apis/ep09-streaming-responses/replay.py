"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows (">>> " and "... " prompts included)."""
import code, io, sys, contextlib

SCENES = {
 "wait": [
  'from pantry import *',
  'Q = "Plan three meals."',
  't = time.perf_counter()',
  'reply = ask(Q)',
  'round(time.perf_counter() - t, 1)',
  'reply',
 ],
 "first": [
  'timings(Q)',
 ],
 "timeout": [
  'ask(Q, max_tokens=128000)',
 ],
 "flag": [
  's = client.messages.create(model=MODEL,',
  '    max_tokens=300, messages=msgs(Q),',
  '    stream=True)',
  's.response.headers["content-type"]',
  'type(s).__name__',
 ],
 "parse": [
  'evs = list(events(open("saved.txt").read()))',
  'len(evs)',
  'evs[3]["delta"]',
 ],
 "flow": [
  '[e["type"] for e in evs][:4]',
  '[e["type"] for e in evs][-4:]',
 ],
 "delta": [
  'for ev in s:',
  '    if ev.type == "content_block_delta":',
  '        print(ev.delta.text, end="")',
  '',
 ],
 "stop": [
  'evs[-2]["delta"]["stop_reason"]',
  'evs[-2]["usage"]',
  'evs[0]["message"]["usage"]["output_tokens"]',
 ],
 "textstream": [
  'm = ask_live(Q)',
 ],
 "final": [
  'm.content[0].text',
  'm.stop_reason',
  'm.usage.output_tokens',
 ],
 "errors": [
  'try:',
  '    ask_live("busy: plan three meals")',
  'except anthropic.APIStatusError as e:',
  '    print("\\n" + e.type)',
  '',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    more = False
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more2 = con.push(line)
        print(("... " if more else ">>> ") + line)
        sys.stdout.write(buf.getvalue())
        more = more2
