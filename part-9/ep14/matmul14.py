"""Matmul GFLOP/s at several sizes, CPU vs MPS (fp32). Local, one machine. Median of 7 after warm-up."""
import time, statistics, json, torch
torch.manual_seed(14)
def sync(d):
    if d == "mps": torch.mps.synchronize()
def bench(fn, d, reps=7):
    for _ in range(3): fn()
    sync(d); ts = []
    for _ in range(reps):
        sync(d); t = time.perf_counter(); fn(); sync(d); ts.append(time.perf_counter() - t)
    return statistics.median(ts)
print("torch", torch.__version__, "threads", torch.get_num_threads(), "mps", torch.backends.mps.is_available())
res = []
for n in [128, 512, 1024, 2048, 4096]:
    row = {"n": n, "gflop": round(2 * n**3 / 1e9, 3)}
    for d in ["cpu", "mps"]:
        a = torch.randn(n, n, device=d); b = torch.randn(n, n, device=d)
        s = bench(lambda: a @ b, d)
        row[d + "_ms"] = round(s * 1e3, 3); row[d + "_gflops"] = round(2 * n**3 / s / 1e9, 1)
    row["mps_over_cpu"] = round(row["cpu_ms"] / row["mps_ms"], 2)
    print(json.dumps(row)); res.append(row)
json.dump(res, open("matmul.json", "w"), indent=1)
