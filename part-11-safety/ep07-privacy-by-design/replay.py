"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "datamap": ["from privacy07 import *",
             "data_map(BEFORE)"],
 "flags": ["f = flags(BEFORE)",
           "len(f)",
           "Counter(problem for what, problem in f)",
           "f[:3]"],
 "regex": ["m = TESTSET[26]['text']",
           "m",
           "detect(m)"],
 "score": ["res, misses = evaluate(detect)",
           "table(res)",
           "misses[:3]",
           "evaluate(lambda t: detect(t, False))[0]['CARD']"],
 "presidio": ["res, _ = evaluate(presidio)",
              "table(res)",
              "evaluate(lambda t: presidio(t, 0))[0]['PHONE']"],
 "pseudo": ["v = Vault()",
            "v.pseudonymise(TESTSET[26]['text'])",
            "v.val",
            "v.pseudonymise(TESTSET[10]['text'])",
            "v.pseudonymise(TESTSET[39]['text'])"],
 "roundtrip": ["msg = 'I am Rui Costa. Send BK-1006 to YY4 4HJ.'",
               "msg += ' Email rui@example.com'",
               "sent, raw, back = ask(msg, v)",
               "sent",
               "raw",
               "back",
               "'Rui' in open('last_request.json').read()"],
 "minimise": ["a = size(whole_record('C004'))",
              "b = size(just_what_is_needed('BK-1006'))",
              "a, b",
              "just_what_is_needed('BK-1006')",
              "round(1 - b['tokens'] / a['tokens'], 2)",
              "(a['tokens']-b['tokens']) * 10_000 * 1.80 / 1e6"],
 "retention": ["import tempfile; tmp = tempfile.mkdtemp()",
               "db = make_db(f'{tmp}/helper.db')",
               "ages(db)",
               "purge(db, days=30)",
               "ages(db)"],
 "deletion": ["find(db, 'rui@example.com')",
              "r = delete_customer(db, 'C004', v)",
              "r",
              "find(db, 'rui@example.com')",
              "find(db, 'BK-1006')"],
 "whole": ["flags(AFTER)"],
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
