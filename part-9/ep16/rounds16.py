"""Step by step, one Bookshop Helper prompt: each round's draft guesses, target picks, and what is kept (k=4)."""
import sys, os, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec16 as S
key = sys.argv[1] if len(sys.argv) > 1 else "damaged"
tok = S.tok; K = 4
ids = S.encode(tok, key, "cpu")["input_ids"]; L = ids.shape[1]
print("prompt:", key, "| question:", S.PROMPTS[key][1])
rows = []
r = 0
while ids.shape[1] - L < 64:
    r += 1
    guess, picks, n = S.show_round(ids, K)
    keep = picks[:n + 1]
    if S.EOS in keep: keep = keep[:keep.index(S.EOS) + 1]
    keep = keep[:64 - (ids.shape[1] - L)]
    g = [tok.decode([t]) for t in guess]; p = [tok.decode([t]) for t in picks]
    print(f"round {r}: draft {g} | target {p} | accepted {n} | kept {[tok.decode([t]) for t in keep]}")
    rows.append({"round": r, "draft": g, "target": p, "accepted": n, "kept": [tok.decode([t]) for t in keep]})
    ids = torch.cat([ids, torch.tensor([keep])], 1)
    if keep[-1] == S.EOS: break
print("reply:", repr(tok.decode(ids[0, L:], skip_special_tokens=True)))
json.dump(rows, open(f"rounds_{key}.json", "w"), indent=1)
# compact table for the screen
print()
print("round  draft guesses               kept")
acc = 0
for r in rows:
    g = "".join(r["draft"]).strip().replace("\n", " ")
    tail = "end" if "<|im_end|>" in r["kept"] else "1"
    print(f"{r['round']:>3}    {g:<27} {r['accepted']} + {tail}")
    acc += r["accepted"]
print(f"{ids.shape[1] - L} tokens from {len(rows)} target passes; {acc} of {4 * len(rows)} guesses kept")
