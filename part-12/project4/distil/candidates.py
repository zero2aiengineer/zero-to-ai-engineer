"""Real parameter counts and weight memory for the two candidates, from the cached models (no download).
A: counted from the safetensors header + config. B: built with transformers + PEFT and counted."""
import json, math, os, struct, yaml
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from huggingface_hub import hf_hub_download
from .data import PROJECT, LABELS

PLAN = yaml.safe_load((PROJECT / "plan" / "candidates.yaml").read_text())
BYTES = {"F32": 4, "BF16": 2, "F16": 2}

def weights(repo):
    """(parameter count, bytes, dtype) of floating-point tensors in the cached model.safetensors."""
    f = open(hf_hub_download(repo, "model.safetensors"), "rb")
    head = json.loads(f.read(struct.unpack("<Q", f.read(8))[0]))
    n = b = 0; kinds = set()
    for k, v in head.items():
        if k == "__metadata__" or v["dtype"] not in BYTES: continue
        n += math.prod(v["shape"]); b += math.prod(v["shape"]) * BYTES[v["dtype"]]; kinds.add(v["dtype"])
    return n, b, "/".join(sorted(kinds)).lower()

def licence(repo):
    """The licence tag in the cached model card's YAML header (Part 11 #11 reads it the same way)."""
    text = open(hf_hub_download(repo, "README.md")).read()
    return yaml.safe_load(text.split("---")[1]).get("license")

def count_a():
    repo = PLAN["A"]["base"]
    n, b, dt = weights(repo)
    dim = json.load(open(hf_hub_download(repo, "config.json")))["hidden_size"]
    head = dim * len(LABELS) + len(LABELS)           # logistic regression: one weight per number per label + bias
    return {"id": "A", "base": n, "trainable": head, "mb": b / 1e6, "dtype": dt, "licence": licence(repo)}

def count_b():
    import torch
    from transformers import AutoModelForSequenceClassification, logging
    from peft import LoraConfig, get_peft_model
    logging.set_verbosity_error(); logging.disable_progress_bar()
    repo, cfg = PLAN["B"]["base"], PLAN["B"]["lora"]
    n, b, dt = weights(repo)
    m = AutoModelForSequenceClassification.from_pretrained(repo, num_labels=len(LABELS))
    m = get_peft_model(m, LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"],
                                     target_modules=cfg["target_modules"], task_type="SEQ_CLS"))
    trainable = sum(p.numel() for p in m.parameters() if p.requires_grad)
    return {"id": "B", "base": n, "trainable": trainable, "mb": b / 1e6, "dtype": dt, "licence": licence(repo)}

def candidates():
    rows = [count_a(), count_b()]
    print(f"{'':2}{'base':>12}{'train':>9}{'weights':>10} {'dtype':5} licence")
    for r in rows:
        print(f"{r['id']:2}{r['base']:>12,}{r['trainable']:>9,}{r['mb']:>7.1f} MB {r['dtype']:5} {r['licence']}")
    return rows
