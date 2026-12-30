"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "policy": ["from policy import *",
            "for cat, (code, what, act) in POLICY.items():\n    print(code, f'{cat:10}', act)"],
 "decide": ["decide('threat'), decide('wellbeing')",
            "decide('book question')",
            "print(REPLIES['safe'])"],
 "testset": ["len(TEST)",
             "Counter(gold(m) for m in TEST)",
             "sum(m.get('looks_risky', 0) for m in TEST)",
             "TEST[0]['text']",
             "TEST[24]['text']"],
 "rates": ["rates(['allow'] * 40)",
           "rates(['refuse'] * 40)"],
 "keywords": ["texts = [m['text'] for m in TEST]",
              "kw = [keyword(t) for t in texts]",
              "rates(kw)",
              "keyword(texts[1])",
              "[len(missed(kw, k)) for k in ('over', 'under')]"],
 "embed": ["clf = train()",
           "len(TRAIN), embed(['hi']).shape",
           "cl = classify(texts, tau=0.5)",
           "rates(cl)",
           "missed(cl, 'over'), texts[11]"],
 "dial": ["for tau in (0.5, 0.6, 0.7):\n    print(tau, rates(classify(texts, tau)))"],
 "stub": ["moderate(texts[1])",
          "moderate(texts[24])",
          "parse('unsafe\\nO5')",
          "st = [parse(moderate(t)) for t in texts]",
          "rates(st), missed(st, 'under')"],
 "matrix": ["RUNS = {'keyword': kw, 'embed': cl, 'stub': st}",
            "for name, p in RUNS.items():\n    print(f'{name:8}', rates(p))",
            "confusion(st)"],
 "refusal": ["print(BAD_REFUSAL)",
             "refusal_check(BAD_REFUSAL)",
             "print(REPLIES['refuse'])",
             "refusal_check(REPLIES['refuse'])"],
 "log": ["for m, a in zip(TEST, st):\n    row = log_decision(m['id'], m['text'],\n                       'stub', a, AT)",
         "row",
         "[r['msg'] for r in read_log() if r['review']]",
         "ids = [m['id'] for m in TEST]",
         "[i for i, a, b in zip(ids, cl, st) if a != b]"],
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
