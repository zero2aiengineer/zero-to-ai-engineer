"""Print the on-screen tables from the saved results (no model needed)."""
import json, re, sys
c = json.load(open("cache_mps.json")); r = {x["new"]: x for x in c}
cpu = {x["new"]: x for x in (json.loads(l) for l in open("cache_cpu.out"))}
print("# surprise"); x = r[256]
print(f"use_cache=True    {x['on']:5.2f} s   {x['tok_s_on']:5.1f} tok/s")
print(f"use_cache=False  {x['off']:6.2f} s   {x['tok_s_off']:5.1f} tok/s"); print("same tokens:", x["same_tokens"])
print("# cache-speed"); print("new   on s   off s   ms/token on   off")
for n in [32, 64, 128, 256]: x = r[n]; print(f"{n:<5} {x['on']:.2f}  {x['off']:6.2f}    {x['ms_tok_on']:<13} {x['ms_tok_off']}")
print(f"CPU at 256: {cpu[256]['ms_tok_on']} vs {cpu[256]['ms_tok_off']} ms/token; all same_tokens:", all(v['same_tokens'] for v in list(r.values()) + list(cpu.values())))
print("# kv-size")
for l in open("cfg.out"):
    m = re.search(r"L=(\d+) .* MB ([\d.]+) per_tok (\d+)", l)
    if m: print("tokens", m.group(1), "MB", m.group(2), "bytes/token", m.group(3))
print("# prefill"); print("context  prefill ms  1 token ms  no cache ms  prefill tok/s")
for x in json.load(open("step_mps.json")): print(f"{x['context']:<8} {x['prefill_ms']:>8}    {x['step_on_ms']:>8}    {x['step_off_ms']:>9}    {x['prefill_tok_s']}  decode tok/s {1000/x['step_on_ms']:.0f}")
print("# batch"); print("batch  seconds  tok/s total  each  TTFT ms")
B = json.load(open("batch_mps.json"))
for x in B: print(f"{x['batch']:<6} {x['secs_64']:<8} {x['tok_s_total']:<12} {x['tok_s_each']:<5} {x['ttft_ms']}")
x = B[-1]; print("# waste (batch 16)")
print("prompt tokens real", x["real_prompt_tokens"], "slots", x["prompt_slots"], "padding", x["pad_share"])
print("reply lengths", *x["lens"]); print("reply slots", x["slots_new"], "used", x["useful_new"], "wasted", x["wasted_new_share"])
print("ratios: cache 256 MPS", round(r[256]['off'] / r[256]['on'], 2), "batch16/1 tok/s", round(B[-1]['tok_s_total'] / B[0]['tok_s_total'], 2), "each", round(B[-1]['tok_s_each'] / B[0]['tok_s_each'], 2))
