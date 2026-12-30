"""Compute-bound vs memory-bound: a big matmul vs an elementwise op on the SAME 4096x4096 fp32 data. Local, one machine."""
import time, statistics, json, torch
torch.manual_seed(14)
def sync(d):
    if d == "mps": torch.mps.synchronize()
def bench(fn, d, reps=7):
    for _ in range(3): fn()
    ts = []
    for _ in range(reps):
        sync(d); t = time.perf_counter(); fn(); sync(d); ts.append(time.perf_counter() - t)
    return statistics.median(ts)
n = 4096; B = 4  # fp32 bytes
res = {}
for d in ["cpu", "mps"]:
    x = torch.randn(n, n, device=d); y = torch.randn(n, n, device=d); out = torch.empty(n, n, device=d)
    mm = bench(lambda: torch.matmul(x, y, out=out), d)
    ew = bench(lambda: torch.add(x, y, out=out), d)
    mm_flop, mm_bytes = 2 * n**3, 3 * n * n * B       # read x, y, write out (at least)
    ew_flop, ew_bytes = n * n, 3 * n * n * B          # one add per element; read x, y, write out
    res[d] = dict(matmul_ms=round(mm*1e3, 2), add_ms=round(ew*1e3, 2),
                  matmul_gflops=round(mm_flop/mm/1e9, 1), add_gflops=round(ew_flop/ew/1e9, 1),
                  matmul_gbs=round(mm_bytes/mm/1e9, 1), add_gbs=round(ew_bytes/ew/1e9, 1))
res["data_MB"] = round(n * n * B / 1e6, 1)
res["ai_matmul"] = round(2 * n**3 / (3 * n * n * B), 1)
res["ai_add"] = round(n * n / (3 * n * n * B), 3)
print(json.dumps(res, indent=1)); json.dump(res, open("bound.json", "w"), indent=1)
