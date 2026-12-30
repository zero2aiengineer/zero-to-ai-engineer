"""Print the on-screen tables from the saved JSON results."""
import json, sys
c = sys.argv[1]
if c == "matmul":
    print("n     CPU GFLOP/s  MPS GFLOP/s  MPS/CPU")
    for r in json.load(open("matmul_run2.json")):
        print(f"{r['n']:<5} {r['cpu_gflops']:<12.0f} {r['mps_gflops']:<12.0f} {r['mps_over_cpu']}")
if c == "bound":
    b = json.load(open("bound_run2.json"))
    print("dev  op      ms     GFLOP/s  GB/s")
    for d in ["cpu", "mps"]:
        r = b[d]
        print(f"{d:<4} matmul  {r['matmul_ms']:<6} {r['matmul_gflops']:<8.0f} {r['matmul_gbs']}")
        print(f"{d:<4} add     {r['add_ms']:<6} {r['add_gflops']:<8.0f} {r['add_gbs']:.0f}")
if c == "matvec":
    print("batch  us    GFLOP/s  FLOPs/byte")
    for r in json.load(open("matvec.json")):
        if r["device"] == "mps": print(f"{r['batch']:<6} {r['us']:<5} {r['gflops']:<8.0f} {r['ai']}")
