"""Step 2: train the router. Out-of-fold probabilities on the training set (for picking a threshold later),
then the final router on all 133 training messages, merged and saved. Test and hard set scored once."""
import os, sys, json, pathlib, time
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
torch.set_num_threads(4)
from sklearn.model_selection import StratifiedGroupKFold
from data import texts, y, groups, tr, te, LABELS, SHARED
from lora20 import train, probs, tok
HERE = pathlib.Path(__file__).parent
hard = [json.loads(l) for l in (SHARED / "hard_test_ep10.jsonl").open()]
TX = [texts[i] for i in tr]; TY = [y[i] for i in tr]; TG = [groups[i] for i in tr]
oof = [None] * len(tr)
for k, (a, b) in enumerate(StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=9).split(TX, TY, TG)):
    assert not {TG[i] for i in a} & {TG[i] for i in b}
    m, _, s = train([TX[i] for i in a], [TY[i] for i in a])
    for i, p in zip(b, probs(m, [TX[i] for i in b])): oof[i] = p
    print("fold", k, "train", len(a), "val", len(b), "acc", sum(max(range(6), key=lambda c: oof[i][c]) == TY[i] for i in b), "/", len(b), f"{s:.1f}s", flush=True)
model, losses, secs = train(TX, TY)
tp = sum(p.numel() for p in model.parameters() if p.requires_grad); ap = sum(p.numel() for p in model.parameters())
print(f"trainable {tp:,} of {ap:,} ({100 * tp / ap:.4f}%)")
print(f"loss epoch 1 {losses[0]:.3f}  epoch 20 {losses[-1]:.3f}  {secs:.1f} s")
P = {"oof": oof, "oof_y": TY, "oof_text": TX,
     "test": probs(model, [texts[i] for i in te]), "test_y": [y[i] for i in te], "test_text": [texts[i] for i in te],
     "hard": probs(model, [h["text"] for h in hard]), "hard_y": [LABELS.index(h["label"]) for h in hard], "hard_text": [h["text"] for h in hard]}
acc = {s: sum(max(range(6), key=lambda c: p[c]) == t for p, t in zip(P[s], P[s + "_y"])) for s in ["test", "hard"]}
print(f"test {acc['test']}/47   hard {acc['hard']}/42")
merged = model.merge_and_unload().eval()
merged.config.id2label = dict(enumerate(LABELS)); merged.config.label2id = {l: i for i, l in enumerate(LABELS)}
merged.save_pretrained(HERE / "router_fp32"); tok.save_pretrained(HERE / "router_fp32")
with torch.no_grad():
    mp = probs(merged, P["test_text"] + P["hard_text"])
print("merged max prob diff", max(abs(a - b) for x, z in zip(mp, P["test"] + P["hard"]) for a, b in zip(x, z)))
json.dump(P, open(HERE / "probs.json", "w"))
