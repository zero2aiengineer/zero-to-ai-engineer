"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "stuck": [
  'from agent import *',
  'r = call([{"role": "user", "content": Q}])',
  'r.stop_reason',
  'r.content[-1].input',
 ],
 "messages": [
  'Q',
  'messages = [{"role": "user", "content": Q}]',
  'len(messages)',
 ],
 "tools": [
  'TOOLS[0] == {"name": "get_order",\n "description":\n   "Look up one order by id, e.g. BK-1001.",\n "input_schema": {\n   "type": "object",\n   "properties": {"order_id": {"type": "string"}},\n   "required": ["order_id"]}}',
  'TOOLS[0]["input_schema"]["required"]',
  '[t["name"] for t in TOOLS]',
  'f = FUNCS["check_stock"]',
  'f("Bread")["in_stock"]',
 ],
 "tool-use": [
  'r = call(messages)',
  '[b.type for b in r.content]',
  'b = r.content[1]',
  'b.id, b.name',
  'b.input',
 ],
 "tool-result": [
  'out = FUNCS[b.name](**b.input)',
  'out["status"]',
  'res = {"type": "tool_result",\n       "tool_use_id": b.id,\n       "content": json.dumps(out)}',
  'asst = {"role": "assistant",\n        "content": r.content}',
  'messages += [asst, {"role": "user",\n                    "content": [res]}]',
  'len(messages)',
 ],
 "rules": [
  'try: call(messages[:2])\nexcept anthropic.BadRequestError as e:\n    print(e.body["error"]["message"])',
  'run_tool(b)["tool_use_id"]',
  'run_tool(b)["is_error"]',
 ],
 "runaway": [
  'G',
  'search_help("gift wrapping")[0]["id"]',
  'search_help("gift box")[0]["id"]',
 ],
 "trace": [
  'print(agent_no_limit(Q))',
 ],
 "max-steps": [
  'print(agent(G))',
 ],
 "fixed": [
  'print(agent(Q))',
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
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
