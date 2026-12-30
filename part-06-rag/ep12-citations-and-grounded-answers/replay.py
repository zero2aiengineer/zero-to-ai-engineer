"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Code cards (defs.py) run silently first."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
from defs import CARDS

SCENES = {
 "hook": ['from grounded import *',
          'q = "Do you sell audiobooks?"',
          'top(q)',
          'ids = [i for i, s in search(q, 2)]',
          'print(generate(bare(q, ids)))'],
 "trace": ['q2 = "How long do I have to return a paperback?"',
           'ids2 = [i for i, s in search(q2, 2)]',
           'print(generate(bare(q2, ids2)))'],
 "tag": ['peek(bare(q2, ids2))'],
 "rules": ['peek(augment(q2, ids2))'],
 "cite": ['a2 = generate(augment(q2, ids2))', 'print(a2)'],
 "parse": ['cites(a2)', 'text["returns-books"][:40]'],
 "nofit": ['search(q2, 1)', 'search(q, 1)', 'ids'],
 "unknown": ['a = generate(augment(q, ids))', 'print(a)', 'cites(a)'],
 "check": ['q4 = "Is shipping free?"',
           'ids4 = [i for i, s in search(q4, 2)]',
           'a4 = generate(augment(q4, ids4))',
           'print(a4)',
           'check(a4, ids4)', 'check(a2, ids2)', 'check(a, ids)', 'ids4'],
 "api": ['r.content[0].text'],
 "pointer": ['c = r.content[0].citations[0]',
             'c.type, c.document_index, c.document_title',
             'c.cited_text[:40]',
             's, e = c.start_char_index, c.end_char_index',
             'text["returns-books"][s:e] == c.cited_text'],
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
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
