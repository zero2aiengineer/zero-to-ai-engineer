"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. 'counts' is not on screen as code: it
prints the numbers used on the compare card."""
import code, io, contextlib

SCENES = {
 "ask": [
  'from agent import *',
  'from plan import check_plan, execute',
  'import textwrap',
  'PARTS',
 ],
 "fail": [
  'reply, used = no_plan(REQ)',
  '[u["tool"] for u in used]',
  'print(reply)',
 ],
 "miss": [
  'covered(used)',
  'len(covered(used)), len(PARTS)',
  'n_calls_noplan = len(CALLS)',
 ],
 "plan": [
  'plan = make_plan(REQ)',
  'for s in plan["steps"]:\n    print(s["tool"], *s["args"].values())',
 ],
 "check": [
  'check_plan(plan, CUSTOMER)',
  'bad = {"steps": [\n {"tool": "refund_all", "args": {}},\n {"tool": "get_order",\n  "args": {"order_id": "BK-1003"}}]}',
  'for p in check_plan(bad, CUSTOMER): print(p)',
 ],
 "observe": [
  'before = len(CALLS)',
  'done, st = execute(plan, CUSTOMER, replan)',
  'st',
 ],
 "budget": [
  'mid = len(CALLS)',
  'd2, s2 = execute(plan, CUSTOMER, stubborn())',
  's2',
 ],
 "finish": [
  'print(textwrap.fill(write_reply(done), 40))',
  'covered(done)',
 ],
 "counts": [
  'print("no plan: model calls", n_calls_noplan, "tool calls", len(used), "parts", len(covered(used)))',
  'print("plan: model calls", 1 + (mid - before) + 1, "tool steps", len(done), "parts", len(covered(done)))',
  'print("stubborn run: model calls", len(CALLS) - mid - 1, "tool steps", len(d2))',
  'print("all calls", CALLS)',
 ],
 "whole": [
  'exec(open("whole.py").read())',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for src in lines:
        first, *rest = src.split("\n")
        print(">>> " + first)
        for r in rest:
            print("... " + r)
        if rest:
            print("...")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for r in src.split("\n"):
                con.push(r)
            con.push("")
        print(buf.getvalue(), end="")
