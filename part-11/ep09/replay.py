"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry.
No network, no model, no key: the only 'model' is stub.py's example reply."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "define": ["from aiact import *",
            "AI_SYSTEM",
            "is_ai_system(FEATURES['router'])",
            "is_ai_system(KEYWORD_RULE)"],
 "roles": ["roles(FEATURES['chat'])",
           "roles(FEATURES['cv'])"],
 "scope": ["in_scope('UK', output_used_in_eu=False)",
           "in_scope('UK', output_used_in_eu=True)"],
 "banned": ["f = {**AI, 'infers_emotion': True,\n     'place': 'work'}",
            "tier, found = screen(f)",
            "tier, found[0][0]"],
 "highrisk": ["tier, found = screen(FEATURES['cv'])",
              "tier",
              "for art, what in found:\n    print(art, what)"],
 "disclose": ["from stub import ask",
              "q = 'Is BK-1001 on its way?'",
              "print(first_reply(ask(q)))",
              "for art, what in screen(FEATURES['voice'])[1]:\n    print(art, what)"],
 "screen": ["report(FEATURES)"],
 "gpai": ["gpai_role(trains_own_model=False)",
          "gpai_role(True, train_flops=3e25)"],
 "dates": ["from timeline import *",
           "print(IN_FORCE, OMNIBUS_IN_FORCE)",
           "moved()"],
 "timeline": ["from datetime import date",
              "timeline(date(2026, 12, 26))"],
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
