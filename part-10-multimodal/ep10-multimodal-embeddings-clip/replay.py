"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
os.environ["HF_HUB_OFFLINE"] = "1"

SCENES = {
 "pairs": ['from draw import make', 'train = make(240, 30, seed=10)', 'len(train)',
           'img, cap, a = train[7]', 'img.size', 'cap', 'a["count"], a["torn"]'],
 "encoders": ['from lab import *', 'm = load(None)  # untrained toy',
              'minilm([cap]).shape', 'embed_texts(m, [cap]).shape',
              'embed_images(m, [img]).shape',
              'sum(p.numel() for p in m.parameters())'],
 "cosine": ['pick = [7, 5, 12, 1, 0]  # held-out pairs',
            'I = embed_images(m, [images[i] for i in pick])',
            'T = embed_texts(m, [captions[i] for i in pick])',
            'I.norm(dim=1)', 'S = I @ T.T  # 5 x 5 cosines', 'S.diag().round(decimals=2)',
            'S.argmax(dim=1)  # best caption per image'],
 "loss": ['import json, math', 'round(math.log(32), 2)  # pure guessing',
          'log = json.load(open("train_log.json"))', 'log["loss"][0], log["loss"][-1]',
          'log["epochs"], log["seconds"]'],
 "matrix": ['m = load("toyclip.pt")  # trained',
            'I = embed_images(m, [images[i] for i in pick])',
            'T = embed_texts(m, [captions[i] for i in pick])',
            'S = I @ T.T', 'S.diag().round(decimals=2)', 'S.argmax(dim=1)'],
 "real": ['import realclip as clip  # real model, local',
          'sum(p.numel() for p in clip.model.parameters())',
          'clip.embed_images([img]).shape', 'clip.embed_texts([cap]).shape',
          'S = clip.similarity(pick)  # same 5 pairs', 'S.diag().round(decimals=2)', 'S.argmax(dim=1)'],
 "zeroshot": ['zero_shot(load(None), COL, "colour")', 'zero_shot(m, COL, "colour")',
              'zero_shot(m, TORN, "torn")',
              'clip.zero_shot(COL, "colour")', 'clip.zero_shot(TORN, "torn")',
              'clip.zero_shot(clip.KIND, "kind", kinds=clip.ALL)',
              'clip.confusion(clip.KIND, "kind")'],
 "search": ['top = search(m, "a red book with a torn corner")', 'top',
            '[attrs[i]["colour"] for i, s in top]', '[attrs[i]["torn"] for i, s in top]',
            'search(m, "an order slip with a barcode")',
            'q = "a red book with a torn corner"', 'top = clip.search(q)  # real CLIP', 'top',
            '[attrs[i]["colour"] for i, s in top]', '[attrs[i]["torn"] for i, s in top]',
            'clip.search("an order slip with a barcode")'],
 "count": ['zero_shot(m, CNT3, "count")', 'four = make(60, 0, seed=13, counts=(4,))',
           'zero_shot(m, CNT, "count", four)', 'picks(m, CNT, four)',
           'clip.zero_shot(CNT3, "count")', 'clip.zero_shot(CNT, "count", four)',
           'mx = make(160, 0, seed=14, counts=(1, 2, 3, 4))',
           'clip.zero_shot(CNT, "count", mx)', 'clip.picks(CNT, mx)'],
 "text": ['zero_shot(m, TIT, "title")', 'zero_shot(m, TIT, "title")  # toy', 'm14 = load("toyclip_title14.pt")',
          'zero_shot(m14, TIT, "title", big)',
          'clip.zero_shot(TIT, "title")', 'clip.zero_shot(TIT, "title", big)',
          'clip.zero_shot(clip.SIX, "title", clip.six)',
          'clip.zero_shot(clip.SIX, "title", clip.six14)'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith(("def ", "for ")) or "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
