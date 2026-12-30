"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
os.environ["HF_HUB_OFFLINE"] = "1"
SCENES = {
 "inputs": ["from copyright11 import *",
            "for k, v in TOUCH.items():\n    print(f'{k:<9}', v)"],
 "tdm": ["s29a('study')",
         "s29a('router')",
         "len(s29a('scrape'))"],
 "outputs": ["author(human_author=True)",
             "author(human_author=False)",
             "cgw_expires(2026)"],
 "ukpolicy": ["timeline()",
              "months_from(ASSENT, 9)"],
 "euact": ["len(gpai_duties(open_source=False))",
           "for d in gpai_duties(open_source=True):\n    print(d)"],
 "cards": ["models = check_models()",
           "table(models)",
           "models[-1]['where']"],
 "pkgs": ["pkgs = check_packages()",
          "table(pkgs)",
          "pkgs[0]['licence']",
          "pkgs[-1]['licence']"],
 "notices": ["review(models + pkgs)",
             "write_notices(models + pkgs)",
             "print(line('NOTICES.md', 'clip'))"],
 "provlog": ["log = demo_log()",
             "for k, v in log.rows()[0].items():\n    print(f'{k:<11}', v)",
             "log.problems()"],
 "gate": ["r = log.add('reviews', 'scraped review site',\n            'unknown', '2026-12-26')",
          "log.problems()",
          "log.trainable()"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            lines = entry.split("\n")
            for ln in lines:
                con.push(ln)
            if "\n" in entry and lines[0].rstrip().endswith(":"):
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
