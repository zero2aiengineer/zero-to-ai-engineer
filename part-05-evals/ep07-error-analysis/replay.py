"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. One console for the whole film."""
import code, io, sys, contextlib, os
sys.path.insert(0, os.getcwd())

SCENES = {
 "data": ['import json',
          'd = json.load(open("outputs_50.json"))',
          'outs = d["outputs"]',
          'len(outs)'],
 "read": ['o = outs[1]', 'o["question"]', 'o["reply"]'],
 "note": ['notes = json.load(open("notes_50.json"))',
          'notes["o02"]',
          'len(notes), len(notes) / len(outs)'],
 "group": ['groups = json.load(open("groups_50.json"))',
           'notes["o09"]', 'groups["o09"]', 'groups["o02"]',
           'len(set(groups.values()))'],
 "count": ['from collections import Counter',
           'count = Counter(groups.values())',
           'for g, n in count.most_common():',
           '    print(n, g)', ''],
 "saturate": ['seen, new = set(), []',
              'for i in range(0, 50, 10):',
              '    ids = {o["id"] for o in outs[i:i+10]}',
              '    g = {groups[k] for k in ids & groups.keys()}',
              '    new.append(len(g - seen))',
              '    seen |= g',
              '',
              'new'],
 "fix": ['outs[1]["reply"]'],
 "check": ['from checks import A, invents',
           'hits = {o["id"] for o in outs if invents(o)}',
           'mine = {k for k in groups if groups[k] == A}',
           'len(hits), hits == mine'],
 "rerun": ['d2 = json.load(open("outputs_50_v2.json"))',
           'v2 = d2["outputs"]',
           'v2[1]["reply"]',
           'sum(invents(o) for o in v2)',
           'notes2 = json.load(open("notes_50_v2.json"))',
           'len(notes2)'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"=== {name}")
    for ln in lines:
        print((">>> " if not ln.startswith(" ") and ln else "... ") + ln)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(ln)
        if buf.getvalue():
            print(buf.getvalue(), end="")
