"""Replay REPL lines through code.InteractiveConsole and print a transcript."""
import code, sys, io, contextlib
con = code.InteractiveConsole({})
LINES = ['from hook import ask', 'ask("How many eggs?")', 'ask("And milk?")']
for line in LINES:
    print(">>> " + line)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        con.push(line)
    sys.stdout.write(buf.getvalue())
