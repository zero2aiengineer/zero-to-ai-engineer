"""Achieved memory bandwidth: elementwise add on 8192x8192 fp32 (268 MB per tensor). Local, one machine. Median of 7."""
import time, statistics, torch
def sync(d):
    if d == "mps": torch.mps.synchronize()
n = 8192
for d in ["cpu", "mps"]:
    x = torch.randn(n, n, device=d); y = torch.randn(n, n, device=d); o = torch.empty_like(x)
    for _ in range(3): torch.add(x, y, out=o)
    ts = []
    for _ in range(7):
        sync(d); t = time.perf_counter(); torch.add(x, y, out=o); sync(d); ts.append(time.perf_counter() - t)
    s = statistics.median(ts); print(d, f"{s*1e3:.2f} ms", f"{3*n*n*4/s/1e9:.1f} GB/s")
