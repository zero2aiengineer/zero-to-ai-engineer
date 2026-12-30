"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "email": ['from chain import *',
           'print(one_prompt(JO))  # example reply'],
 "why": ['o = get_order("BK-1005")',
         'o["delivered"], TODAY',
         'print(search_help("damaged")[0]["text"])'],
 "extract": ['ask = extract(JO)', 'ask', 'check_ask(ask, JO)'],
 "facts": ['f = facts(ask)', 'f'],
 "bad-id": ['bad = extract(SAM)', 'bad', 'chain(SAM)', 'TRACE'],
 "draft": ['d1 = draft(JO, f)', 'print(d1)'],
 "check": ['ok, why = check_draft(d1, f)', 'ok, why',
           'check_draft("Sorry!", f)'],
 "retry": ['d2 = draft(JO, f, fix=why)',
           'print(d2)', 'check_draft(d2, f)', 'len(d2)'],
 "run": ['out = chain(JO)', 'TRACE', 'calls(), out["to_staff"]',
         'out = chain(RUI)', 'TRACE', 'calls()'],
 "big": ['text = one_prompt(JO)', 'print(text)', 'TRACE', 'calls()',
         'check_draft(text, facts(ask))'],
 "counts (not on screen)": ['facts(extract(RUI))', 'out = chain(RUI); out'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line:
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
