"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)

Q_CA = '"How much does delivery to Canada cost?"'
SCENES = {
 "kb": ['from rag import *', 'len(text_pages())', 'IMAGES'],
 "miss": ['T = Index(text_pages())',
          f'T.search({Q_CA}, k=2)',
          'pages = {d["source"]: d["text"] for d in T.docs}',
          'pages["delivery-cost"][-44:]'],
 "textidx": ['T.vecs.shape', 'T.vecs[0][:3].round(3)',
             'T.search("I forgot my password", k=1)'],
 "recall": ['txt, img = split()', 'len(txt), len(img)',
            'recall(T, 3, txt)', 'recall(T, 3, img)',
            'T.search("What chest size is a medium T-shirt?", k=1)'],
 "ocr": ['import json',
         'ocr = json.load(open("ocr.json"))',
         'ocr["delivery_zones.png"]["tesseract"][:2]',
         'len(ocr["delivery_zones.png"]["tesseract"])',
         'ocr["delivery_zones.png"]["vision"][1:7]'],
 "ocrrecall": ['A = Index(text_pages() + ocr_pages())',
               'recall(A, 3, img)', 'recall(A, 3)',
               f'A.search({Q_CA}, k=2)'],
 "lost": ['ocr["returns_flow.png"]["vision"][1:7]',
          'ocr["size_table.png"]["vision"][2:9]'],
 "vision": ['from mm import *',
            'q = "Cash or store credit for an opened book?"',
            'reply, src, use = answer(q)',
            'src',
            'json.load(open("last.json"))[:2]',
            'reply'],
 "cost": ['tokens("returns_flow.png")',
          '[tokens(f)[1] for f in IMAGES]',
          'round(667 * 1.80 / 1_000_000, 6)  # USD',
          'round(10_000 * 667 * 1.80 / 1e6, 2)  # USD'],
 "cite": [f'q = {Q_CA}', 'reply, src, use = answer(q)',
          'src', 'reply', 'cited(reply)', 'check(reply, src)'],
 "citecheck": ['q = "Can I return a book given as a present?"',
               'reply, src, use = answer(q)', 'src', 'reply',
               'check(reply, src)'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith(("def ", "for ", "class ")) or "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
