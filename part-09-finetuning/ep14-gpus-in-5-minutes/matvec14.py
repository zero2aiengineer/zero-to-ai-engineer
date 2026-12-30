"""One token at a time = matrix x vector. SmolLM2-360M-sized layer (960 -> 2560), fp16 on MPS and fp32 on CPU.
Batch 1 vs batch 64: same weights read, 64x the maths. Local, one machine."""
import time, statistics, json, torch
torch.manual_seed(14)
def sync(d):
    if d == "mps": torch.mps.synchronize()
def bench(fn, d, reps=9, inner=50):
    for _ in range(3): fn()
    ts = []
    for _ in range(reps):
        sync(d); t = time.perf_counter()
        for _ in range(inner): fn()
        sync(d); ts.append((time.perf_counter() - t) / inner)
    return statistics.median(ts)
res = []
for d, dt in [("cpu", torch.float32), ("mps", torch.float16)]:
    W = torch.randn(2560, 960, device=d, dtype=dt)
    for bsz in [1, 64]:
        x = torch.randn(bsz, 960, device=d, dtype=dt)
        s = bench(lambda: x @ W.T, d)
        flop = 2 * bsz * 960 * 2560; wbytes = W.numel() * W.element_size()
        r = dict(device=d, dtype=str(dt).split('.')[1], batch=bsz, us=round(s*1e6, 1),
                 gflops=round(flop/s/1e9, 1), weight_MB=round(wbytes/1e6, 2), ai=round(flop/wbytes, 1))
        print(json.dumps(r)); res.append(r)
json.dump(res, open("matvec.json", "w"), indent=1)
