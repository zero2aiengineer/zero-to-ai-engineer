"""Does real bitsandbytes 4-bit + PEFT LoRA run on this laptop? CPU, cached MiniLM only."""
import os, platform, torch
os.environ["HF_HUB_OFFLINE"] = "1"
import bitsandbytes, peft, transformers
from transformers import AutoModel, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
MINI = "sentence-transformers/all-MiniLM-L6-v2"
print(platform.machine(), platform.system(), "cuda", torch.cuda.is_available(),
      "bitsandbytes", bitsandbytes.__version__, "peft", peft.__version__, "transformers", transformers.__version__)
full = AutoModel.from_pretrained(MINI)
print("fp32 footprint MB", round(full.get_memory_footprint() / 1e6, 1))
cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
model = AutoModel.from_pretrained(MINI, quantization_config=cfg, device_map="cpu")
print("4-bit footprint MB", round(model.get_memory_footprint() / 1e6, 1))
print(type(model.encoder.layer[0].attention.self.query).__name__)
model = prepare_model_for_kbit_training(model)
model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, target_modules=["query", "key", "value", "dense"]))
model.print_trainable_parameters()
tok = AutoTokenizer.from_pretrained(MINI)
b = tok(["Where is my order BK-1003?", "Do you ship to Spain?"], return_tensors="pt", padding=True)
loss = model(**b).last_hidden_state.float().pow(2).mean()
loss.backward()
n = sum(1 for p in model.parameters() if p.grad is not None)
print("backward ran; tensors with grads", n)
