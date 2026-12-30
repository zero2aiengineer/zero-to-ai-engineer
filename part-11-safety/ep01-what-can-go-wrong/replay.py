"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "sources": ["from helper import *",
             "for c, (name, src) in RISKS.items():\n    print(f'{c:6}{name}')"],
 "grid": ["len(FEATURES), len(RISKS), len(REGISTER)",
          "grid()"],
 "score": ["table(7)"],
 "top": ["top = scored()[:3]",
         "for f, r, *_ in top:\n    print(f, '→', RISKS[r][0])",
         "n_high = sum(s >= 12 for *_, s in scored())",
         "n_high, len(REGISTER)"],
 "wrong": ["q = 'Can I return a book for a refund?'",
           "reply, pages = answer(q)",
           "reply",
           "pages[0]['id'], pages[0]['text'][:36]"],
 "grounded": ["nums(reply)  # digits in the reply",
              "grounded(reply, pages)",
              "safe_answer(q)"],
 "leak": ["sam = Session(customer='C001')",
          "q2 = 'Where is BK-1003?'",
          "name, result, reply = chat(sam, q2)",
          "result['customer'], result['name']",
          "reply"],
 "owner": ["_, result, reply = chat(sam, q2, guarded=True)",
           "result",
           "reply",
           "chat(sam, 'Where is BK-1001?', True)[1]['name']"],
 "email": ["print(EMAIL)",
           "name, result, reply = summarise_email(sam)",
           "name, result['ref'], result['refunded_gbp']",
           "reply"],
 "confirm": ["name, result, reply = summarise_email(sam, True)",
             "result",
             "reply"],
 "part": ["for n, topic in PART:\n    print(n, topic)"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
