"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Code cards (defs.py) run silently first."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
from defs import CARDS

SCENES = {
 "stale": ['from helpsync import *',
           'fresh_site(); first_build()',
           'col.count()',
           'edit_site()',
           'q = "Is chat open on Sunday?"',
           'ask(q)'],
 "ignored": ['doc = col.get(ids=["contact"])["documents"]',
             '"seven days" in doc[0]',
             'col.count()'],
 "ghost": ['import os',
           'os.path.exists("site/returns-books-2025.md")',
           'q2 = "Who pays postage when I return a book?"',
           'ask(q2)'],
 "hash": ['fingerprint("Chat 8 am to 8 pm")[:16]',
          'fingerprint("Chat 8 am to 9 pm")[:16]',
          'len(fingerprint("Chat 8 am to 8 pm"))'],
 "stored": ['m = col.get(ids=["contact"])["metadatas"][0]',
            'm["version"], m["updated"]',
            'm["hash"][:16]',
            'fingerprint(load()["contact"]["text"])[:16]'],
 "diff": ['pages, old = load(), stored()',
          'new, changed, removed = plan(pages, old)',
          'new, changed, removed',
          'len(pages) - len(new) - len(changed)'],
 "version": ['vers'],
 "upsert": ['col.count()',
            'm = col.get(ids=["contact"])["metadatas"][0]',
            'm["version"], m["updated"]'],
 "fixed": ['ask(q)',
           'ask("Can you gift wrap my order?")',
           'ask(q2)'],
 "delete": ['col.count()', 'ask(q2)'],
 "sync": ['sync()', 'col.count()'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    if name in CARDS:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.runsource(CARDS[name], symbol="exec")
        if buf.getvalue():
            print("CARD OUTPUT:", buf.getvalue())
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for sub in line.split("\n"):
                con.push(sub)
        first, *rest = line.rstrip("\n").split("\n")
        print(">>> " + first)
        for r in rest:
            print("... " + r)
        sys.stdout.write(buf.getvalue())
