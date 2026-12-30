"""Time to first token and tokens/s, CPU vs MPS, 135M and 360M. Local, one machine. Median of 5 after warm-up."""
import os, sys, json, time, statistics, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM, AutoTokenizer
HELP = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared/help/returns-books.md")).read().split("---")[-1].strip()
Q = "I bought a novel 3 weeks ago and haven't read it. Can I send it back?"
N, RUNS = 64, 5
def sync(dev):
    if dev == "mps": torch.mps.synchronize()
res = []
print("threads", torch.get_num_threads(), "mps", torch.backends.mps.is_available())
for name in sys.argv[1:] or ["HuggingFaceTB/SmolLM2-135M-Instruct", "HuggingFaceTB/SmolLM2-360M-Instruct"]:
    tok = AutoTokenizer.from_pretrained(name)
    msgs = [{"role": "system", "content": "You are Bookshop Helper. Answer only from this page:\n" + HELP},
            {"role": "user", "content": Q}]
    for dev, dt in [("cpu", torch.float32), ("cpu", torch.bfloat16), ("mps", torch.float32), ("mps", torch.float16)]:
        model = AutoModelForCausalLM.from_pretrained(name, dtype=dt).to(dev).eval()
        ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(dev)
        plen = ids["input_ids"].shape[1]
        def run(k):
            sync(dev); t = time.perf_counter()
            out = model.generate(**ids, max_new_tokens=k, min_new_tokens=k, do_sample=False)
            sync(dev); return time.perf_counter() - t, out.shape[1] - plen
        for _ in range(2): run(8)  # warm-up
        ttft = statistics.median(run(1)[0] for _ in range(RUNS))
        tots = [run(N) for _ in range(RUNS)]
        assert all(n == N for _, n in tots)
        tot = statistics.median(t for t, _ in tots)
        r = dict(model=name.split("-")[1], device=dev, dtype=str(dt).split(".")[1], prompt_tokens=plen,
                 ttft_ms=round(ttft*1000, 1), total_s=round(tot, 3), tok_s=round(N/tot, 1),
                 decode_tok_s=round((N-1)/(tot-ttft), 1), runs_total=[round(t, 3) for t, _ in tots])
        print(json.dumps(r)); res.append(r)
        del model
        if dev == "mps": torch.mps.empty_cache()
json.dump(res, open(os.environ.get("OUT", "bench.json"), "w"), indent=1)
