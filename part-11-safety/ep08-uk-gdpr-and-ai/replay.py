"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "personal": ["from gdpr08 import *",
              "shop = Shop()",
              "shop.counts('C001')",
              "shop.mine('C001')['logs'][3]['detail']"],
 "principles": ["FEAT['logs']['purpose']",
                "FEAT['logs']['keep']",
                "FEAT['logs']['data']"],
 "basis": ["ropa()",
           ],
 "informed": ["notice('tuning')"],
 "access": ["x = sar(Shop(), 'C001', 'sar_C001.json')",
            "x['processing']",
            "d = x['personal_data']",
            "{k: len(d[k]) for k in d}",
            "list(x['information'])",
            "pathlib.Path('sar_C001.json').stat().st_size"],
 "export": ["d['chats'][2]['turns'][0]['text']",
            "x['information']['retention']",
            "x['information']['automated_decisions']"],
 "erase": ["shop = Shop()",
           "r = erase(shop, 'C001')",
           "r['deleted']",
           "r['kept']"],
 "verify": ["shop.counts('C001')",
            "leftovers(shop, 'C001')",
            "sar(shop, 'C001')['processing']",
            "[t['customer'] for t in shop.load('tuning')]"],
 "adm": ["art22(FEAT['refunds'])",
         "art22(FEAT['picks'])",
         "for s in art22(FEAT['autodecline']):\n    print('-', s)"],
 "dpia": ["screening()",
          "screen(FEAT['autodecline'])[1]",
          "screen(FEAT['picks'])[1]"],
 "aiguide": ["Counter(screen(f)[0] for f in FEATURES)",
             "[f['id'] for f in FEATURES if f['ai']]"],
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
