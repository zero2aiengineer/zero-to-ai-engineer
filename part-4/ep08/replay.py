"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "stale": [
  'from pantry import *',
  'STOCK',
  'ask("How many eggs do I have?")',
 ],
 "setup": [
  'get_stock("eggs")',
  'get_stock("flour")',
 ],
 "define": [
  'TOOLS[0]["name"]',
  'TOOLS[0]["input_schema"]["required"]',
  'len(TOOLS[0]["description"].split(". "))',
 ],
 "ask": [
  'q = "How many eggs do I have?"',
  'msgs = [{"role": "user", "content": q}]',
  'r = send(msgs)',
  'r.stop_reason',
  'call = r.content[-1]',
  'call.name, call.input',
  'call.id',
 ],
 "run": [
  'out = get_stock(**call.input)',
  'out',
  'res = run_tool(call)',
  'res["tool_use_id"], res["content"]',
 ],
 "result": [
  'msgs.append({"role": "assistant",',
  '             "content": r.content})',
  'msgs.append({"role": "user",',
  '             "content": [res]})',
  'r2 = send(msgs)',
  'r2.stop_reason',
  'r2.content[0].text',
 ],
 "loop": [
  'chat("How many eggs do I have?")',
 ],
 "error": [
  'STOCK["flour"]',
  'chat("Do I have any flour?")',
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
# show the flour tool_result too
print("===== flour tool_result")
con.push('from types import SimpleNamespace as NS')
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    con.push('bad = run_tool(NS(id="toolu_stub02", input={"item": "flour"}))')
    con.push('bad["content"]')
    con.push('bad["is_error"]')
print(buf.getvalue())
