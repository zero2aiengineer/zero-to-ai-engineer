"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Then save the pictures the film uses, from the same tensors. Toy, not a real model."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)

SCENES = {
 "schedule": ['import torch',
              'from toy import T, betas, abar',
              'T',
              'round(betas[0].item(), 4)',
              'round(betas[-1].item(), 4)',
              's = abar.sqrt()  # how much image is kept',
              'ts = (250, 500, 1000)',
              '[round(s[t - 1].item(), 3) for t in ts]'],
 "forward": ['from toy import noisy',
             'from lab import book, similarity',
             'x0 = book()  # 28 x 28, scaled to [-1, 1]',
             'g = torch.Generator().manual_seed(1)',
             'eps = torch.randn(x0.shape, generator=g)',
             'xs = {t: noisy(x0, torch.tensor([t]), eps)\n      for t in (250, 500, 1000)}',
             '[similarity(xs[t], x0) for t in xs]'],
 "predict": ['from toy import Net',
             'from lab import load, batch_loss',
             '_ = torch.manual_seed(0)',
             'fresh = Net()',
             'sum(p.numel() for p in fresh.parameters())',
             'batch_loss(fresh)  # untrained',
             'net = load()',
             'batch_loss(net)    # after training'],
 "loss": ['import json',
          'log = json.load(open("loss.json"))',
          'log["steps"], log["batch"], log["seconds"]',
          'L = log["loss"]',
          'round(L[0], 3)                 # first step',
          'round(sum(L[-500:]) / 500, 3)  # last 500'],
 "sample": ['from toy import sample',
            'import time; t0 = time.perf_counter()',
            'x, frames = sample(net, label=0, seed=7,\n    keep=(1000, 750, 500, 250, 100, 0))',
            'round(time.perf_counter() - t0, 1)  # seconds',
            'from lab import nearest',
            'nearest(x[0])'],
 "steer": ['outs = [sample(net, label=c, seed=7)[0]\n        for c in (0, 1, 2)]',
           '[nearest(o[0]) for o in outs]',
           'from collections import Counter',
           'mix = sample(net, label=3, n=48, seed=2)[0]',
           'Counter(nearest(m) for m in mix)  # no label'],
 "guidance": ['from lab import match, spread',
              'G = {}',
              'for w in (0, 3):\n    G[w], _ = sample(net, 0, n=48, w=w, seed=2)\n    print(w, match(G[w], 0), spread(G[w]))',
              ],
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
    sys.stdout.flush()

# pictures from the same objects
ns = con.locals
from lab import png
png([ns["x0"]] + [ns["xs"][t] for t in (250, 500, 1000)], "forward.png")
png([ns["frames"][t] for t in (1000, 750, 500, 250, 100, 0)], "frames.png")
png([o[0] for o in ns["outs"]], "labels.png")
png(list(ns["G"][0][:6]), "guide0.png", scale=4, gap=8)
png(list(ns["G"][3][:6]), "guide3.png", scale=4, gap=8)
print("saved forward.png frames.png labels.png guide0.png guide3.png")
