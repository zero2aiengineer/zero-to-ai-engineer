"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "bug": ['from coder import *', 'fresh_repo()',
         'import sys; sys.path.insert(0, "repo")',
         'from shop import issue_refund, get_order',
         'get_order("BK-1001")["total_gbp"]',
         'issue_refund("BK-1001", 13.98)'],
 "guess": ['print(run_tests())'],
 "tools": ['src = read_file("shop.py")', 'len(src.splitlines())',
           'read_file("../coder.py")'],
 "edit": ['edit_file("shop.py", "total", "sum")',
          'edit_file("shop.py", "no such text", "x")'],
 "tests": ['print(run_tests())', 'len(run_tests())'],
 "loop": ['fresh_repo(); CALLS.clear(); TRACE.clear()',
          'answer = fix("Full refunds are refused.")'],
 "caught": ['print(NOTES[3])  # example reply',
            'print(TRACE[3][2])',
            'print(NOTES[5])  # example reply'],
 "green": ['print(answer)  # example reply', 'diff()', 'print(run_tests())'],
 "counts (not on screen)": ['len(CALLS), len(TRACE)', 'CALLS',
             '[(s, n) for s, n, _ in TRACE]', 'print(TRACE[2][2])'],
 "limits": ['CALLS.clear()','fresh_repo()',
            'fix("Full refunds are refused.", max_steps=3)',
            'print(run_tests())', 'len(CALLS)'],
 "guard": ['edit_file("test_shop.py", "13.98", "1")',
           'edit_file("../coder.py", "a", "b")'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line or line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
