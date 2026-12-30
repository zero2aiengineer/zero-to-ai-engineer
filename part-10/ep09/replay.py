"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)

SCENES = {
 "make": ['from PIL import Image', 'clip = Image.open("clip.gif")',
          'clip.n_frames', 'clip.size', 'clip.info["duration"]  # ms per frame',
          '1000 / clip.info["duration"]  # fps'],
 "frames": ['from lab import *', 'fr, fps = load_clip()',
            'len(fr), fps, fr[0].shape', 'len(fr) / fps  # seconds',
            '640 * 360 * 3  # bytes in one RGB frame',
            '640 * 360 * 3 * len(fr)  # the whole clip, raw',
            'import os; os.path.getsize("clip.gif")'],
 "every": ['keep1 = every(len(fr), fps, step_s=1.0)',
           'len(keep1)', 'keep1[11:14]',
           'pick = range(122, 128)  # person in view',
           'any(i in pick for i in keep1)'],
 "diff": ['diff(fr[50], fr[49])  # parcel slides',
          'diff(fr[110], fr[109])  # only the clock',
          'diff(fr[124], fr[123])  # person walks in',
          'keepd = changes(fr, thresh=2)',
          'len(keepd)', 'keepd[:6]  # parcel slides', 'keepd[6:]  # the pick',
          'any(i in pick for i in keepd)'],
 "cost": ['tokens(640, 360)  # per frame',
          'n = {"all": 200, "1 fps": 20, "diff": 13}',
          '{k: v * 299 for k, v in n.items()}',
          'round(usd(200 * 299, 1.80), 4)  # made-up price',
          'hour = 3600 * 10 * 299  # 1 hour at 10 fps',
          'hour, round(usd(hour, 1.80), 2)',
          'tokens(320, 180)  # half size'],
 "send": ['import os, anthropic',
          'client = anthropic.Anthropic()  # stub URL',
          'MODEL = os.environ["MODEL"]',
          'content = blocks(keepd, fps)  # lab.py',
          'q = "Who took BK-1004, and when?"',
          'content.append({"type": "text", "text": q})',
          'len(content), content[0]',
          'content[1]["type"], content[1]["source"]["type"]',
          'msg = client.messages.create(\n    model=MODEL, max_tokens=300,\n    messages=[{"role": "user",\n               "content": content}])',
          'last()["images"], last()["first"]',
          'msg.content[0].text  # example reply'],
 "audio": ['sr, x = load_wav("track.wav")',
           'sr, len(x) / sr',
           't = loud(x, sr)  # loud 0.1 s windows',
           't[0], t[-1], len(t)',
           'around = range(110, 141)  # 11 s to 14 s',
           'len(around) * 299, 200 * 299',
           'len(x) * 2  # bytes of audio, 16-bit'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for j, part in enumerate(line.split("\n")):
                con.push(part)
            con.push("")
        first, *rest = line.split("\n")
        print(">>> " + first)
        for r in rest:
            print("... " + r)
        out = buf.getvalue()
        if out:
            print(out, end="")
