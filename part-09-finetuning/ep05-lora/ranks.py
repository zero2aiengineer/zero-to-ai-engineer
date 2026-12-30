"""Train the router with LoRA at one rank (alpha = r) and print params and held-out accuracy."""
import os, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
os.environ["HF_HUB_OFFLINE"] = "1"
import torch
from transformers import AutoModelForSequenceClassification
from peft import LoraConfig, get_peft_model
from lora_ep05 import NAME, acc, train
r = int(sys.argv[1])
torch.manual_seed(9)
base = AutoModelForSequenceClassification.from_pretrained(NAME, num_labels=6)
cfg = LoraConfig(r=r, lora_alpha=r, lora_dropout=0.1, target_modules=["query", "value"], task_type="SEQ_CLS")
m = get_peft_model(base, cfg)
print("rank", r)
m.print_trainable_parameters()
losses, secs = train(m, epochs=20)
print("losses", losses[0], losses[-1], "seconds", secs)
print("acc", acc(m))
