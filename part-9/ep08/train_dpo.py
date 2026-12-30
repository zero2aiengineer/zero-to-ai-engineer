"""DPO on SmolLM2-135M-Instruct with a LoRA adapter, TRL DPOTrainer, CPU, seeded. Usage: train_dpo.py outdir [lr] [epochs]"""
import sys, pathlib, json, time; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import torch
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from peft import LoraConfig
from trl import DPOConfig, DPOTrainer
OUT = sys.argv[1]; LR = float(sys.argv[2]) if len(sys.argv) > 2 else 5e-5; EP = float(sys.argv[3]) if len(sys.argv) > 3 else 4
set_seed(9)

def to_row(r):  # TRL conversational preference format: prompt / chosen / rejected
    return {"prompt": messages(r["prompt"]),
            "chosen": [{"role": "assistant", "content": r["chosen"]}],
            "rejected": [{"role": "assistant", "content": r["rejected"]}]}
train = Dataset.from_list([to_row(r) for r in TRAIN])
test = Dataset.from_list([to_row(r) for r in TEST])

tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
args = DPOConfig(output_dir=OUT, beta=0.1, learning_rate=LR, num_train_epochs=EP,
                 per_device_train_batch_size=4, per_device_eval_batch_size=4, max_length=256,
                 logging_steps=1, eval_strategy="epoch", save_strategy="no", seed=9,
                 use_cpu=True, bf16=False, gradient_checkpointing=False, report_to="none", disable_tqdm=True)
trainer = DPOTrainer(model=model, args=args, train_dataset=train, eval_dataset=test,
                     processing_class=tok, peft_config=lora)
trainer.model.print_trainable_parameters()
t0 = time.time()
first = trainer.evaluate(); print("eval before:", {k: round(v, 3) for k, v in first.items() if "reward" in k or k == "eval_loss"})
trainer.train()
print(f"train wall time {time.time()-t0:.1f} s")
trainer.save_model(OUT + "/adapter")
pathlib.Path(OUT + "/log_history.json").write_text(json.dumps([first] + trainer.state.log_history, indent=1))
