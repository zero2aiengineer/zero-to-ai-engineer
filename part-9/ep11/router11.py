"""Train episode 5's LoRA router (r 8, seed 9), merge the adapter into the weights, save fp32 copy."""
import os, sys, json, pathlib, time
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
from data import texts, y, tr, te, LABELS
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from peft import LoraConfig, get_peft_model
HERE = pathlib.Path(__file__).parent
name = "sentence-transformers/all-MiniLM-L6-v2"
tok = AutoTokenizer.from_pretrained(name)
torch.manual_seed(9)
base = AutoModelForSequenceClassification.from_pretrained(name, num_labels=6)
model = get_peft_model(base, LoraConfig(r=8, lora_alpha=8, lora_dropout=0.1,
                       target_modules=["query", "value"], task_type="SEQ_CLS"))
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-3)
g = torch.Generator().manual_seed(9); torch.manual_seed(9)
t0 = time.time()
for ep in range(20):
    model.train()
    order = torch.randperm(len(tr), generator=g).tolist()
    for s in range(0, len(order), 16):
        idx = [tr[j] for j in order[s:s + 16]]
        b = tok([texts[i] for i in idx], padding=True, return_tensors="pt")
        out = model(**b, labels=torch.tensor([y[i] for i in idx]))
        opt.zero_grad(); out.loss.backward(); opt.step()
print("train s", round(time.time() - t0, 1))
merged = model.merge_and_unload().eval()
merged.config.id2label = dict(enumerate(LABELS)); merged.config.label2id = {l: i for i, l in enumerate(LABELS)}
with torch.no_grad():
    p = merged(**tok([texts[i] for i in te], padding=True, return_tensors="pt")).logits.argmax(1).tolist()
print("test acc", sum(a == y[i] for a, i in zip(p, te)), "/", len(te))
merged.save_pretrained(HERE / "router_fp32"); tok.save_pretrained(HERE / "router_fp32")
