"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "rag-bot": [
  'from agent import *',
  'q = "When do refunds reach my card?"',
  'print(answer(q))',
 ],
 "bk1003": [
  'q = "Where is my order BK-1003?"',
  'print(answer(q))',
 ],
 "the-data": [
  'o = get_order("BK-1003")',
  'o["status"], o["shipping"]',
  'o["items"][0]["title"]',
 ],
 "one-call": [
  'h = "When do refunds reach my card?"',
  'search_help(h, k=1)[0]["id"]',
 ],
 "workflow": [
  'print(workflow(q))',
  'workflow("Is Maps of the Sea in stock?")',
 ],
 "tool-use": [
  'msgs = [user(q)]',
  'r = ask_model(msgs)',
  'r.stop_reason',
  'b = r.content[0]',
  'b.name, b.input',
 ],
 "tool-result": [
  'res = run_tools(r)',
  'res[0]["type"], res[0]["tool_use_id"]',
  'msgs += [assistant(r), user(res)]',
  'r2 = ask_model(msgs)',
  'r2.stop_reason',
 ],
 "loop-run": [
  'text, steps = run(q); steps',
  'q2 = "Compare BK-1003 and BK-1007"',
  'text, steps = run(q2); steps',
  'print(text)',
 ],
 "stop": [
  'run("Check all my orders", max_steps=3)',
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
