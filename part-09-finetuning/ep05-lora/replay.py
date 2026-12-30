"""Replays every REPL and code-card line shown on screen through a real interactive console."""
import code, sys, pathlib, os
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "setup": ['import os, torch', 'from lora_ep05 import *'],
 "slow": ['from transformers import AutoModel', 'enc = AutoModel.from_pretrained(NAME)',
   'sum(p.numel() for p in enc.parameters())',
   'from huggingface_hub import hf_hub_download', 'full = hf_hub_download(NAME, "model.safetensors")',
   'os.path.getsize(full)'],
 "matrix": ['q = enc.encoder.layer[0].attention.self.query', 'q.weight.shape', 'q.weight.numel()',
   'q.weight.requires_grad = False'],
 "delta": ['r = 8', 'A = torch.randn(r, 384) * 0.01', 'B = torch.zeros(384, r)', 'A.shape, B.shape', '(B @ A).shape'],
 "rank": ['def lora_params(r):\n    A = torch.zeros(r, 384)  # r x k\n    B = torch.zeros(384, r)  # d x r\n    return A.numel() + B.numel()',
   '[lora_params(r) for r in (1, 4, 8, 16)]', 'round(lora_params(8) / q.weight.numel(), 3)'],
 "zero": ['msg = "Has BK-1004 shipped yet?"', 'ids = tok(msg, return_tensors="pt").input_ids',
   'x = enc.embeddings(input_ids=ids)', 'x.shape',
   'old = q(x)', 'new = q(x) + x @ A.T @ B.T', 'torch.equal(old, new)'],
 "peft": ['from transformers import AutoModelForSequenceClassification as Seq',
   'from peft import LoraConfig, get_peft_model',
   'cfg = LoraConfig(r=8, lora_alpha=8,\n    lora_dropout=0.1,\n    target_modules=["query", "value"],\n    task_type="SEQ_CLS")',
   '_ = torch.manual_seed(9)', 'base = Seq.from_pretrained(NAME, num_labels=6)',
   'before = logits(base)', 'model = get_peft_model(base, cfg)',
   'model.print_trainable_parameters()'],
 "step0": ['torch.equal(before, logits(model))', 'acc(model)'],
 "train": ['losses, secs = train(model, epochs=20)', 'losses[0], losses[-1]', 'secs', 'acc(model)', 'misses(model)'],
 "save": ['model.save_pretrained("router-lora")', 'sorted(os.listdir("router-lora"))',
   'path = "router-lora/adapter_model.safetensors"', 'os.path.getsize(path)', 'os.path.getsize(full)',
   'from safetensors.torch import load_file', 'sd = load_file(path)',
   'len(sd), sum(v.numel() for v in sd.values())'],
 "merge": ['before = logits(model)', 'merged = model.merge_and_unload()', 'type(merged).__name__',
   'after = logits(merged)', 'p0, p1 = before.argmax(1), after.argmax(1)', 'torch.equal(p0, p1)',
   '(before - after).abs().max()', 'acc(merged)'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}", flush=True)
    for l in lines:
        print(">>> " + l.replace("\n", "\n... "), flush=True)
        for x in l.split("\n"):
            con.push(x)
        if "\n" in l: con.push("")
        sys.stdout.flush()
