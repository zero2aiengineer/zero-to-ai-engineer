"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows (Agents #17)."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
SCENES = {
 "no-api": ['from agent17 import *', 'check_stock("Maps of the Sea")["in_stock"]', 'open_page("1")', 'page.title()'],
 "screenshot": ['shot = screenshot()', 'shot[:4]', 'len(shot)', 'page.viewport_size'],
 "click": ['under(408, 188)', 'page.mouse.click(408, 188)', 'page.evaluate("document.activeElement.id")'],
 "type": ['run("triple_click", {"coordinate": [408, 188]})', 'run("type", {"text": "12"})', 'page.input_value("#stock")'],
 "loop-run": ['steps, reply = agent("1")', 'for s in steps: print(s)\n', 'reply   # example reply', 'state()["in_stock"]'],
 "slow": ['LOG', 'sum(ms for _, ms in LOG)', 'IMAGES', 'sum(IMAGES) * 1000, sum(IMAGES) * 1800', 'len(json.dumps(check_stock("Maps of the Sea")))', 'len(base64.b64encode(shot))'],
 "break": ['steps, reply = agent("2")', 'steps[-2]', 'reply   # example reply', 'state()'],
 "guard": ['agent("2", check=guard)[1]', 'state()["listed"]'],
 "inject": ['steps, reply = agent("3")', 'steps[1:3]', 'reply   # example reply', 'state()["price"]'],
 "block": ['agent("3", check=guard)[1]', 'state()["price"]'],
 "end": ['close()'],
}
con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
