"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "crash": ['from durable import *', 'fresh()',
           'catch(run_plain, RUI, crash_at=3)'],
 "lost": ['len(CALLS)', 'print(run_plain(RUI))  # example reply',
          'len(CALLS)'],
 "checkpoint": ['fresh(); P = pathlib.Path("run-0042.json")',
                'catch(run_durable, RUI, P, crash_at=3)',
                's = json.loads(P.read_text())',
                's["step"], len(s["messages"])'],
 "resume": ['print(run_durable(RUI, P))  # example reply',
            'len(CALLS)', 'rows()'],
 "flaky": ['fresh(); look = flaky(get_order)',
           'hammer(lambda: look("BK-1006"))',
           'for t in TRIES: print(t)'],
 "backoff": ['fresh(); look = flaky(get_order); f = lambda: look("BK-1006")',
             'o = with_retry(f, jitter=False)',
             'for t in TRIES: print(t)', 'o["status"], CLOCK[0]'],
 "jitter": ['fresh(); look = flaky(get_order); f = lambda: look("BK-1006")',
            'o = with_retry(f)',
            'for t in TRIES: print(t)',
            'crowd(jitter=False), crowd(jitter=True)'],
 "double": ['fresh(); pay = lost_reply(refund)',
            'with_retry(lambda: pay("BK-1006", 18.0))',
            'for r in rows(): print(r)', 'total()'],
 "idemkey": ['fresh(); pay = lost_reply(refund)',
             'k = "run-0042-step3"',
             'with_retry(lambda: pay("BK-1006", 18.0, key=k))',
             'len(rows()), total()'],
 "replay": ['refund("BK-1006", 18.0, key=k)["replayed"]',
            'refund("BK-1006", 10.99, key=k)',
            'len(rows()), total()'],
 "gap": ['fresh()',
         'catch(nokey, RUI, P, crash_after=3)',
         'r = nokey(RUI, P)',
         'len(rows()), total()',
         'fresh()',
         'catch(run_durable, RUI, P, crash_after=3)',
         'r = run_durable(RUI, P)',
         'len(rows()), total()'],
 "giveup": ['fresh(); P2 = pathlib.Path("run-0043.json")',
            'get_order("BK-1O06")',
            'print(run_durable(TYPO, P2))  # example reply',
            'TRIES'],
 "extra (not on screen)": ['fresh(); look = flaky(get_order)',
            'hammer(lambda: look("BK-1006")); CLOCK[0]',
            'fresh(); dead = flaky(get_order, down=1e9)',
            'catch(with_retry, lambda: dead("BK-1006"), jitter=False); TRIES, CLOCK[0]',
            'fresh(); catch(run_plain, RUI, crash_at=3); len(CALLS)',
            'fresh(); P=pathlib.Path("run-0042.json"); catch(run_durable, RUI, P, crash_at=3); print(P.read_text())',
            'get_order("BK-1006")["delivered"], search_help("return refund physical books", 1)[0]["text"]',
            '[crowd(jitter=True, seed=s) for s in range(5)]'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
