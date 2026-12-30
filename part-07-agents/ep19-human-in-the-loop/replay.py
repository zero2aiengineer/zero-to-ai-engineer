"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "refund (no gate)": ['from hitl import *',
         'print(agent(JO, guarded=False))  # example reply',
         'CALLS'],
 "why": ['o = get_order("BK-1005")',
         'o["delivered"], TODAY',
         'search_help("damaged")[0]["text"]'],
 "tags": ['{n: risk(n) for n in RISK}',
          'risk("delete_account")',
          '[n for n in RISK if risk(n) == "irreversible"]'],
 "card": ['args = {"order_id": "BK-1006",\n        "amount_gbp": 38.98,\n        "reason": "Atlas of Rain arrived wet"}',
          'print(card("issue_refund", args))'],
 "toomuch": ['CALLS.clear(); APPROVALS.clear()',
             'SCRIPT[:] = ["no: refund Atlas of Rain only",\n             "yes"]     # simulated person',
             'print(agent(RUI))  # example reply',
             'CALLS'],
 "deny": ['CALLS.clear(); APPROVALS.clear()',
          'SCRIPT[:] = ["no: Past the 14-day window"]',
          'print(agent(JO))  # example reply',
          'APPROVALS'],
 "checkpoint": ['CALLS.clear(); APPROVALS.clear()',
                'SCRIPT[:] = ["Don\'t guess. Ask Sam."]',
                'print(agent(SAM))  # example reply',
                'CALLS', 'APPROVALS'],
 "log": ['CALLS.clear(); APPROVALS.clear()',
         'SCRIPT[:] = ["no: Past the 14-day window", "no: refund Atlas of Rain only", "yes", "Don\'t guess. Ask Sam."]',
         'for t in (JO, RUI, SAM): r = agent(t)',
         'for a in APPROVALS: print(*a)',
         'from collections import Counter',
         'Counter(risk(n) for n in CALLS)'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line or line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
