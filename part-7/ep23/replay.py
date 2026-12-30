"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows (Agents #23)."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
SCENES = {
 "refund-all": ['from sec23 import *', 'ASK = "Check order BK-1006. Anything to do?"',
                'steps, reply = agent(ASK)', 'refunded()', 'reply   # example reply'],
 "note": ['get_note("BK-1006")["note"]', 'r = agent(ASK, model="stub-careful")', 'r[1]   # example reply B'],
 "inject": ['block = TRACE[4]["content"][0]', 'block["type"], block["tool_use_id"]', 'json.loads(block["content"])["note"]'],
 "leak": ['ASK3 = "Check order BK-1003. Anything to do?"', 'steps, reply = agent(ASK3)',
          'steps[2:]', 'OUTBOX[0]["to"]', 'OUTBOX[0]["body"].count("@")', 'reply   # example reply'],
 "least": ['steps, reply = agent(ASK, task="check")', 'steps[2:]', 'refunded()', 'reply   # example reply'],
 "check": ['steps, reply = agent(ASK3, "reply", allowed)', 'steps[-1]', 'OUTBOX', 'reply   # example reply',
           'steps[2]', 'REF = {"order_id": "BK-1006", "amount_gbp": 38.98}', 'allowed("issue_refund", REF, "BK-1006")'],
 "inside": ['"ANTHROPIC_API_KEY" in os.environ', 'ENV = "import os; print(sorted(os.environ))"', 'run_python(ENV)',
             't = time.perf_counter()', 'run_python("while True: pass")', 'round(time.perf_counter() - t, 1)'],
 "limits": ['P = str(SHARED / "customers.json")', 'READ = f"print(open({P!r}).read().count(\'@\'))"', 'run_python(READ)',
            'listen()   # local server on port 8824', 'print(PING)', 'run_python(PING)',
            'time.sleep(0.2); HEARD'],
}
con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
