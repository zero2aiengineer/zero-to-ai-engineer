"""Episode 5's LoRA recipe (r 8, alpha 8, dropout 0.1, query+value, AdamW 2e-3, batch 16, 20 epochs, seed 9)."""
import os, time
os.environ["HF_HUB_OFFLINE"] = "1"
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from peft import LoraConfig, get_peft_model
NAME = "sentence-transformers/all-MiniLM-L6-v2"
tok = AutoTokenizer.from_pretrained(NAME)

def train(X, Y, seed=9, epochs=20, log=None):
    torch.manual_seed(seed)
    base = AutoModelForSequenceClassification.from_pretrained(NAME, num_labels=6)
    model = get_peft_model(base, LoraConfig(r=8, lora_alpha=8, lora_dropout=0.1,
                           target_modules=["query", "value"], task_type="SEQ_CLS"))
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-3)
    g = torch.Generator().manual_seed(seed); torch.manual_seed(seed)
    t0 = time.time(); losses = []
    for ep in range(epochs):
        model.train(); el = []
        order = torch.randperm(len(X), generator=g).tolist()
        for s in range(0, len(order), 16):
            idx = order[s:s + 16]
            b = tok([X[i] for i in idx], padding=True, return_tensors="pt")
            out = model(**b, labels=torch.tensor([Y[i] for i in idx]))
            opt.zero_grad(); out.loss.backward(); opt.step(); el.append(out.loss.item())
        losses.append(sum(el) / len(el))
    model.eval()
    return model, losses, time.time() - t0

@torch.no_grad()
def probs(model, xs):
    return torch.softmax(model(**tok(list(xs), padding=True, return_tensors="pt")).logits, -1).tolist()
