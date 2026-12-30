"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "blind": [
  'from naive import a, b',
  'a.name, dict(a.attributes)',
  'b.name, dict(b.attributes)',
  '"prompt_version" in a.attributes',
 ],
 "setup": [
  'from helper import *',
  'srv = serve()',
  'post("Where is BK-1004?", "C003")["answer"]',
 ],
 "opname": [
  'spans = memory.get_finished_spans()',
  'for s in spans: print(s.name, s.kind)',
 ],
 "model": [
  'a = spans[0].attributes',
  'a["gen_ai.operation.name"]',
  'a["gen_ai.request.model"]',
  'a["gen_ai.response.id"]',
 ],
 "usage": [
  'q = "Is Night Trains in stock?"',
  'r = chat([{"role": "user", "content": q}], "v3")',
  'u = r.usage',
  'u.input_tokens, u.cache_read_input_tokens',
  'b = memory.get_finished_spans()[-1].attributes',
  'b["gen_ai.usage.input_tokens"]',
 ],
 "finish": [
  'fr = "gen_ai.response.finish_reasons"',
  'spans[0].attributes[fr]',
  'spans[2].attributes[fr]',
  'r.stop_reason',
 ],
 "tool": [
  't = spans[1]',
  't.attributes["gen_ai.tool.call.id"]',
  't.parent.span_id == spans[3].context.span_id',
 ],
 "optin": [
  'CAPTURE',
  '"gen_ai.input.messages" in a',
 ],
 "version": [
  'a["gen_ai.prompt.version"]',
  'from traffic import TODAY',
  '[post(q, u)["prompt"] for q, u in TODAY]',
  'len(memory.get_finished_spans())',
 ],
 "query": [
  'db = to_db(memory.get_finished_spans())',
  'for row in db.execute(SQL): print(row)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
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
con.push("srv.shutdown()")
