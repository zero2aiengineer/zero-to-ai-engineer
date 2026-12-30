"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry.
Entries starting with '$ ' are shell commands, run for real (pytest).
No model, no key: replies are stub.py's hand-written example replies.
The only server is mark.serve() on 127.0.0.1:8212, shut down in 'header'."""
import code, io, sys, contextlib, os, pathlib, subprocess, shlex
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "disclose": ["from helper import *",
              "m = chat_reply(Ctx(first=True))",
              "m['label']",
              "print(m['text'])",
              "print(voice_reply(Ctx(first=True))['text'])"],
 "ui": ["from make_ui import build",
        "build()"],
 "paths": ["$ HELPER=helper_v1 python -m pytest tests",
           "$ HELPER=helper python -m pytest tests"],
 "png": ["from mark import *",
         "p = make_cover()",
         "read_mark(p)",
         "read_mark(resave(p, 'copy.png'))"],
 "header": ["srv = serve()",
            "URL = 'http://127.0.0.1:8212/reply'",
            "status, h, body = fetch(URL)",
            "status, h",
            "body['note']",
            "srv.shutdown(); srv.server_close()"],
 "explain": ["from explain import *",
             "decide('BK-1005')[:2]",
             "print(explain('BK-1005'))"],
 "score": ["print(DRAFT)",
           "flesch(DRAFT)",
           "flesch(explain('BK-1005'))"],
 "gate": ["scores = [flesch(explain(o)) for o in ORDERS]",
          "min(scores), max(scores)",
          "all(s >= 60 for s in scores)"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        if entry.startswith("$ "):
            env_kv, cmd = entry[2:].split(" ", 1)
            k, v = env_kv.split("=")
            p = subprocess.run([sys.executable, "-I", "-B"] + shlex.split(cmd)[1:],
                               env={**os.environ, k: v, "COLUMNS": "40"}, capture_output=True, text=True)
            print(entry); sys.stdout.write(p.stdout + p.stderr)
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
