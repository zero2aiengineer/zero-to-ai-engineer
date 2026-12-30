"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. `python replay.py 1` is the first chat session;
`python replay.py 2` is a later session: a new process, empty messages,
and only the SQLite file memory.db carried over."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SESSION1 = {
 "setup": ['from helper import *',
           'm = []',
           'for t in TURNS: print(chat(m, t))\n'],
 "grows": ['len(m)', 'SENT', 'len(SENT), sum(SENT)'],
 "forget": ['ASK', 'chat([], ASK)   # no history sent',
            'chat(list(m), ASK)   # 5 turns sent'],
 "messages": ['m[0]["content"]', '[x["role"] for x in m[:4]]', 'len(m)'],
 "tokens": ['tokens(m[:1])', 'tokens(m)', 'tokens(m) > BUDGET'],
 "trim": ['short = trim(m)', 'len(short), tokens(short)',
          '"BK-1005" in json.dumps(short)',
          '"email" in json.dumps(short)',
          'chat(short, ASK)'],
 "summary": ['note, kept = summarise(m)', 'print(note)',
             's2 = SYSTEM + "\\n" + note',
             'tokens(kept, s2)', 'chat(kept[:], ASK, s2)'],
 "compare": ['q = user(ASK)',
             'tokens(m + [q])', 'tokens(trim(m) + [q])',
             'tokens(kept + [q], s2)'],
 "save": ['m[3]["content"][0]["name"]', 'm[3]["content"][0]["input"]["value"]',
          'for k, v in recall().items(): print(k, "=", v)\n',
          'DB.execute("SELECT COUNT(*) FROM facts").fetchone()'],
}
SESSION2 = {
 "setup2": ['from helper import *'],
 "next-day": ['later = []', 'LATER', 'chat(later, LATER)'],
 "recall": ['print(system_with_memory())',
            'chat([], LATER, system_with_memory())'],
}

con = code.InteractiveConsole({})
for name, lines in (SESSION1 if sys.argv[1] == "1" else SESSION2).items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
