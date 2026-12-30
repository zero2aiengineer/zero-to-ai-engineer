"""Print the film's tables from the saved run files (bench_run1.json, answers_mps.json, mem.out)."""
import json, sys
c = sys.argv[1]
B = json.load(open("bench_run1.json"))
D = {"float32": "fp32", "bfloat16": "bf16", "float16": "fp16"}
if c == "speed":
    print("dev  dtype  TTFT ms  tok/s")
    for r in B:
        if r["model"] == "360M": print(f"{r['device']:4} {D[r['dtype']]:6} {r['ttft_ms']:<8} {r['tok_s']}")
if c == "sizes":
    print("model  dev  dtype  TTFT ms  tok/s  64 tokens")
    for r in B: print(f"{r['model']:6} {r['device']:4} {D[r['dtype']]:6} {r['ttft_ms']:<8} {r['tok_s']:<6} {r['total_s']:.2f} s")
if c == "answers":
    for r in json.load(open("answers_mps.json")):
        if "360M" in r["model"]: print(r["page"], "|", r["q"], "->", repr(r["a"]))
if c == "135":
    for r in json.load(open("answers_mps.json")):
        if "135M" in r["model"]: print(r["page"], "|", r["q"], "->", repr(r["a"][:90]))
