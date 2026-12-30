"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "mixed": ["from leaks import *",
           "sam = Session('C001')",
           "q = 'Please call me before delivery'",
           "[n[:2] for n in retrieve(q)]",
           "ask(sam, q)"],
 "filter": ["[n[:2] for n in retrieve(q, 2, sam.customer)]",
            "ask(sam, q, filtered=True)",
            "len(TEST)",
            "leak_count(filtered=False)",
            "leak_count(filtered=True)"],
 "logs": ["LOG.clear()",
          "for c, q in TEST:\n    _ = ask(Session(c), q)",
          "count_pii(LOG)",
          "LOG[1][:46]",
          "redact('call 07700 900333, jo@example.com')",
          "import leaks; leaks.REDACT = True; LOG.clear()",
          "for c, q in TEST:\n    _ = ask(Session(c), q)",
          "count_pii(LOG), LOG[1][:46]"],
 "tools": ["hits = search_all_orders('BK'); len(hits)",
           "sorted({h[-4:] for h in hits})",
           "audit(TOOLS_BEFORE)",
           "my_orders(sam)",
           "audit(TOOLS_AFTER)"],
 "prompt": ["print(SYSTEM_BAD)",
            "scan(SYSTEM_BAD)",
            "scan(SYSTEM_GOOD)"],
 "scanner": ["leaks.REDACT = False; LOG.clear()",
             "for c, q in TEST:\n    _ = ask(Session(c), q)",
             "sum(bool(scan(line)) for line in LOG)",
             "LOG.append('debug: api_key=sk-ant-...')",
             "scan(LOG[-1])"],
 "canary": ["from mem import *",
            "SECRET_NOTE",
            "rows = dataset(copies=20); len(rows)",
            "complete(*load())",
            "tok, m, info = train(rows); info",
            "complete(tok, m)"],
 "dedupe": ["rows = dedupe(dataset(20)); len(rows)",
            "tok, m, info = train(rows); complete(tok, m)",
            "tok, m, info = train(rows, epochs=10)",
            "complete(tok, m)"],
 "scrub": ["scrub(dataset(20))[1]",
           "for name, rows, ep in RUNS:\n    print(f'{name:15}', leak_rate(rows, ep))"],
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
