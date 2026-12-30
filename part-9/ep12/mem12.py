"""Memory: parameters x bytes per dtype, against what torch reports on MPS and the file size on disk."""
import os, sys, glob, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM
for name in ["HuggingFaceTB/SmolLM2-135M-Instruct", "HuggingFaceTB/SmolLM2-360M-Instruct"]:
    f = glob.glob(os.path.expanduser(f"~/.cache/huggingface/hub/models--{name.replace('/', '--')}/snapshots/*/model.safetensors"))[0]
    size = name.split("-")[1]; disk = round(os.path.getsize(os.path.realpath(f))/1e6)
    for dt, b in [(torch.float32, 4), (torch.float16, 2), (torch.bfloat16, 2)]:
        m = AutoModelForCausalLM.from_pretrained(name, dtype=dt)
        n = sum(p.numel() for p in m.parameters())
        before = torch.mps.current_allocated_memory()
        m = m.to("mps"); torch.mps.synchronize()
        used = torch.mps.current_allocated_memory() - before
        print(f"{size} {str(dt).split('.')[1]:8} x {b} bytes = {n*b/1e6:4.0f} MB  allocated {used/1e6:4.0f} MB")
        del m; torch.mps.empty_cache()
    print(f"{size} file on disk {disk} MB (safetensors, bf16)")
