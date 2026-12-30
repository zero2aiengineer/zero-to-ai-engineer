"""A hand-written greedy speculative decoding loop (no KV cache, for clarity).
Draft proposes k tokens; target checks all k in ONE forward pass; keep the longest agreeing prefix + one target token."""
import sys, os, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common16 import *
tok, target, draft = load("cpu", torch.float32)
EOS = tok.eos_token_id

@torch.no_grad()
def spec_step(ids, k=4):
    d = ids
    for _ in range(k):          # 1 draft k
        nxt = draft(d).logits[0, -1].argmax()
        d = torch.cat([d, nxt.view(1, 1)], 1)
    L = ids.shape[1]
    p = target(d).logits[0, L-1:].argmax(-1)  # 2
    n = 0
    while n < k and d[0, L+n] == p[n]: n += 1  # 3
    keep = p[:n + 1].view(1, -1)
    return torch.cat([ids, keep], 1), n

def speculate(ids, k=4, max_new=64, verbose=False):
    L = ids.shape[1]; rounds = []
    while ids.shape[1] - L < max_new:
        before = ids.shape[1]
        new_ids, n = spec_step(ids, k)
        added = new_ids[0, before:].tolist()
        if EOS in added: added = added[:added.index(EOS) + 1]
        added = added[:max_new - (before - L)]
        rounds.append({"accepted": n, "added": added})
        ids = torch.cat([ids, torch.tensor([added])], 1)
        if added[-1] == EOS: break
    return ids[0, L:].tolist(), rounds

@torch.no_grad()
def show_round(ids, k=4):
    """Print one round: what the draft guessed, what the target picked, what we keep."""
    d = ids
    for _ in range(k):
        d = torch.cat([d, draft(d).logits[0, -1].argmax().view(1, 1)], 1)
    L = ids.shape[1]; guess = d[0, L:].tolist()
    p = target(d).logits[0, L - 1:].argmax(-1).tolist()
    n = 0
    while n < k and guess[n] == p[n]: n += 1
    return guess, p, n

if __name__ == "__main__":
    K = int(os.environ.get("K", 4))
    res = {}
    for key in PROMPTS:
        ids = encode(tok, key, "cpu")["input_ids"]
        out, rounds = speculate(ids, K)
        ref = target.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=64, do_sample=False)[0, ids.shape[1]:].tolist()
        drafted = K * len(rounds); acc = sum(r["accepted"] for r in rounds)
        res[key] = {"k": K, "new_tokens": len(out), "target_passes": len(rounds), "accepted": acc, "drafted": drafted,
                    "accept_rate": round(acc / drafted, 2), "tokens_per_target_pass": round(len(out) / len(rounds), 2),
                    "same_as_plain_greedy": out == ref, "accepted_per_round": [r["accepted"] for r in rounds]}
        print(key, json.dumps(res[key]), flush=True)
    json.dump(res, open(f"spec_k{K}.json", "w"), indent=1)
