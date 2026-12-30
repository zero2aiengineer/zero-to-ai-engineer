"""Print every table shown in episode 11 from the saved results (eval.json, sweep.json, acts.json, wstats.json)."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
E = json.load(open(HERE / "eval.json")); SW = json.load(open(HERE / "sweep.json"))
A = json.load(open(HERE / "acts.json")); WS = json.load(open(HERE / "wstats.json"))
NAMES = [("fp32", "fp32"), ("fp16", "fp16"), ("bf16", "bf16"), ("int8 weight-only", "int8 weight-only"),
         ("int8 dynamic", "int8 dynamic"), ("LLM.int8 t=6", "LLM.int8 (bnb)"), ("nf4", "nf4 4-bit (bnb)")]
cmd = sys.argv[1]
if cmd == "hook":
    print("format  file MB  test   hard   changed")
    for k in ["fp32", "fp16"]:
        r = E[k]; print(f"{k:<8}{r['mb']:<9}{r['test']}/47  {r['hard']}/42  {r['changed']}")
if cmd == "table":
    print("format            MB    test   hard   changed")
    for k, n in NAMES:
        r = E[k]; print(f"{n:<18}{r['mb']:<6}{r['test']}/47  {r['hard']}/42  {r['changed']}")
if cmd == "speed":
    print("format            one msg  batch of 89")
    for k, n in NAMES:
        r = E[k]; print(f"{n:<18}{r['ms1']:<9.2f}{r['ms_batch']:.2f}")
if cmd in ("sweep", "row"):
    print("bits  test   hard   changed")
    for r in SW:
        if r["scale"] == ("tensor" if cmd == "sweep" else "row") and (cmd == "row" or r["bits"] != 3):
            print(f"{r['bits']:<6}{r['test']}/47  {r['hard']:>2}/42  {r['changed']:>2}")
if cmd == "zeros":
    print(f"max |w| {WS['amax']}  median |w| {WS['med']}")
    print(f"4-bit, rounded to 0: tensor {WS['zero']['tensor']}  row {WS['zero']['row']}")
if cmd == "acts":
    print("input to             dims>6  max|x|  median")
    for n in ["layer.0.intermediate", "layer.1.intermediate", "layer.3.intermediate", "layer.5.output"]:
        r = A[f"bert.encoder.{n}.dense"]; print(f"{n:<21}{r['over']:<8}{r['mx']:<8}{r['med']}")
    top99 = sum(1 for r in A.values() if r["top"][0] == 99)
    print(f"dim 99 is the largest in {top99} of {len(A)} layers")
    print(f"dims over 6.0: {sum(r['over'] for r in A.values())} of {sum(1 for _ in A) and 21504}")
if cmd == "bnb":
    for k, n in [("LLM.int8 t=6", "threshold 6.0"), ("int8 t=0", "threshold 0.0")]:
        r = E[k]; print(f"{n}  test {r['test']}/47  hard {r['hard']}/42  changed {r['changed']}")
