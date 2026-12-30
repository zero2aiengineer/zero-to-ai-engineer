"""Replay the lines shown in the film through Python's own interactive console."""
import code, contextlib, io, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
con = code.InteractiveConsole()
def say(line):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        more = con.push(line)
    print(("... " if line.startswith(" ") or line == "" else ">>> ") + line)
    if buf.getvalue(): print(buf.getvalue(), end="")
    return more
quiet = lambda s: con.push(s)
quiet("import time")
quiet("from router import *")
print("## problem / before")
for l in ['route(["Has BK-1003 shipped yet?"])', 'route(["Do you deliver on Saturdays?"])',
          'route(["Can I preorder Small Habits?"])', 'len(train), len(test)']: say(l)
print("## weight")
quiet("q = model.encoder.encoder.layer[0]")
quiet("W = q.attention.self.query.weight")
for l in ['W.shape', 'show(W[0, :4])', 'f"{count(model.encoder):,}"', 'tok.vocab_size', 'cfg.num_hidden_layers, cfg.hidden_size', 'size_mb(model)']: say(l)
print("## head")
for l in ['model.head.weight.shape', 'count(model.head)', 'show(model.head.weight[0, :4])', 'accuracy(test)']: say(l)
quiet("before = snapshot(model)")
print("## loss + gradient (one step by hand)")
quiet("opt = AdamW(model.parameters(), lr=1e-4)")
for l in ['x, y = next(batches(train, 16))', 'loss = loss_fn(model(x), y)', 'loss', 'loss.backward()',
          'tiny(W.grad[0, :4])', 'opt.step()', 'show(W[0, :4])']: say(l)
print("## loop")
quiet("losses = []")
t0 = time.perf_counter()
for l in ['for epoch in range(4):', '    for x, y in batches(train, 16):',
          '        loss = loss_fn(model(x), y)', '        opt.zero_grad()', '        loss.backward()',
          '        opt.step()', '        losses.append(round(loss.item(), 3))', '']: say(l)
print(f"[loop time: {time.perf_counter() - t0:.1f} s, local, one machine, CPU]")
for l in ['len(losses)', 'losses[:4]', 'losses[-4:]']: say(l)
quiet("import json"); quiet("open('losses.json','w').write(json.dumps(losses))")
print("## after")
for l in ['accuracy(test)', 'accuracy(train)', 'route(["Has BK-1003 shipped yet?"])', 'route(["Do you deliver on Saturdays?"])',
          'route(["Can I preorder Small Habits?"])', 'show(W[0, :4])', 'moved(before, model)', 'change(before, model)',
          'tok.vocab_size', 'cfg.num_hidden_layers, cfg.hidden_size', 'f"{count(model):,}"', 'size_mb(model)',
          'len(wrong(test))', 'wrong(test)[:2]']: say(l)
