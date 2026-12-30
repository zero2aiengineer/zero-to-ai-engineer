"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "one-prompt": ['from router import *', 'len(ALL)',
                'len(ROUTES["account"][1])', 'CATS'],
 "route-tool": ['classify("Where is my order BK-1003?")', 'TRACE[-1:]'],
 "forced": ['r = ask_route("I can\'t log in.")',
            'r.stop_reason', 'r.content[0].input'],
 "validate": ['r = ask_route("Do you sell gift cards?")',
              'r.content[0].input   # example reply', 'classify("Do you sell gift cards?")'],
 "run-handler": ['answer("Where is my order BK-1003?")', 'TRACE',
                 'answer("I can\'t log in.")', 'TRACE',
                 'answer("Do you sell gift cards?")', 'TRACE'],
 "misroute": ['q = "When will BK-1007 arrive?"', 'cat, reply = answer(q)   # example replies', 'cat', 'reply', 'TRACE',
              'call("check_stock", title="BK-1007")',
              'handle("order_status", q)'],
 "rules": ['rules("Is Maps of the Sea in stock?")',
           'rules("Can I send back BK-1001?")', 'rules("I can\'t log in.")'],
 "score": ['len(TESTS)', 'accuracy(rules)', 'accuracy(classify)   # example replies'],
 "errors": ['for m in misses(rules): print(m)\n',
            'for m in misses(classify): print(m)\n',
            'TRACE.clear(); _ = [rules(m) for m, _ in TESTS]; TRACE.count("model")',
            'TRACE.clear(); _ = [classify(m) for m, _ in TESTS]; TRACE.count("model")'],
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
