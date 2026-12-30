"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)

SCENES = {
 "pixels": ['from PIL import Image', 'import numpy as np',
            'img = np.array(Image.open("receipt.png"))',
            'img.shape', 'img.dtype', 'img[0, 0]', 'img[398, 40]'],
 "channels": ['img[395:401, 40:46, 0]', 'img[505, 142]', 'img.size'],
 "resize": ['from lab import find', 'find(448, 672, "Order")',
            'find(224, 336, "Order")', 'find(112, 168, "Order")',
            'find(112, 168, "TOTAL")'],
 "patches": ['P = 16', 'H, W, C = img.shape', 'H // P, W // P',
             'N = (H // P) * (W // P); N',
             'grid = img.reshape(42, P, 28, P, C)',
             'patches = grid.swapaxes(1, 2)', 'patches.shape'],
 "flatten": ['X = patches.reshape(N, P * P * C)', 'X.shape',
             'X[0][:6]', 'blank = (X == X[0]).all(axis=1)',
             'int(blank.sum())'],
 "embed": ['rng = np.random.default_rng(0)',
           'Wt = rng.normal(0, 0.02, (768, 8))  # toy',
           'E = (X / 255) @ Wt', 'E.shape',
           'pos = rng.normal(0, 0.02, (N, 8))  # toy',
           'Z = E + pos', 'Z[0, :4].round(2)'],
 "tokens": ['def n(w, h, p=16): return (w // p) * (h // p)',
            'n(224, 336), n(448, 672), n(896, 1344)',
            'n(448, 672, p=32)',
            'import math',
            'math.ceil(448 / 28) * math.ceil(672 / 28)'],
 "send": ['import base64, os, anthropic',
          'raw = open("receipt.png", "rb").read()',
          'len(raw)',
          'data = base64.b64encode(raw).decode()',
          'len(data)', 'data[:16]',
          'client = anthropic.Anthropic()  # stub URL',
          'MODEL = os.environ["MODEL"]'],
 "reply": [
           'block = {"type": "image",\n         "source": {"type": "base64",\n                    "media_type": "image/png",\n                    "data": data}}',
           'ask = {"type": "text",\n       "text": "What is the total?"}',
           'msg = client.messages.create(\n    model=MODEL, max_tokens=300,\n    messages=[{"role": "user",\n               "content": [block, ask]}])',
           'last()[0]  # what the stub received',
           'msg.content[0].text  # example reply'],
}

con = code.InteractiveConsole({})
con.push("from lab import last")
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
