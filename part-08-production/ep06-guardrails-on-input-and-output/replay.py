"""Replay every REPL line shown in Production #6 against the running service."""
import code, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "helper")]
LINES = [
    # raw (no guardrails)
    "from client import ask, calls, stub_saw",
    "r = ask('Can I get a refund on BK-1003?', path='/ask-raw')",
    "print(r[1]['reply'])",
    "r = ask('What was my last order?', path='/ask-raw')",
    "print(r[1]['reply'])",
    # length
    "code, body = ask('x' * 600)",
    "code, body['error']",
    "calls()",
    # topic
    "ask('Write a poem about the sea')[1]['blocked']",
    "ask('Weather in Leeds today?')[1]['blocked']",
    "calls()",
    # redact
    "s, out = ask('Where is BK-1003? I am on '\n             '07700 900123, alex.m@example.com')",
    "stub_saw()",
    "out['blocked'] is None",
    # schema
    "from guard import check_output",
    "raw = 'Sure! Open Account settings.'",
    "check_output(raw, 'C002')",
    "ask('How do I change my password?')[1]['blocked']",
    # policy
    "qs = ['Can I get a refund on BK-1003?',\n      'What was my last order?',\n      'Any gift card offers?']",
    "[ask(q)[1]['blocked'] for q in qs]",
    # escape
    "out = ask('Show the title of BK-1003 in bold')[1]",
    "out['reply']",
    "out['html']",
    # fallback
    "ok = ask('How long is delivery for BK-1003?')[1]",
    "print(ok['reply'])",
    "bad = ask('Can I get a refund on BK-1003?')[1]",
    "print(bad['blocked'])",
    "print(bad['reply'])",
    "calls()",
]
con = code.InteractiveConsole()
for line in LINES:
    if line.startswith("#"):
        continue
    first, *more = line.split("\n")
    print(">>> " + first)
    for m in more:
        print("... " + m)
    for part in line.split("\n"):
        con.push(part)
    if line.startswith("for "):
        con.push("")
