"""Fine-tune all-MiniLM-L6-v2 on (question, right page) pairs with MultipleNegativesRankingLoss."""
import json, sys, time, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import torch
from datasets import Dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss
from sentence_transformers.sentence_transformer.training_args import BatchSamplers
from transformers import TrainerCallback
from common17 import BASE, load_pages, split17, ep09, ranks, metrics, HERE

EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 else 4
LR = float(sys.argv[2]) if len(sys.argv) > 2 else 2e-5
OUT = sys.argv[3] if len(sys.argv) > 3 else "tuned17"
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 17
torch.manual_seed(SEED); random.seed(SEED)
torch.set_num_threads(4)
pages = load_pages(); train, test = split17(); easy = ep09()
model = SentenceTransformer(BASE, device="cpu")
before = {"test": metrics(ranks(model, pages, test)), "ep09": metrics(ranks(model, pages, easy)),
          "train": metrics(ranks(model, pages, train))}
pairs = Dataset.from_dict({"anchor": [q for q, _ in train], "positive": [pages[p] for _, p in train]})
loss = MultipleNegativesRankingLoss(model)          # scale 20, cosine similarity (defaults)
args = SentenceTransformerTrainingArguments(
    output_dir=str(HERE / "runs17"), num_train_epochs=EPOCHS, per_device_train_batch_size=16,
    learning_rate=LR, warmup_steps=0.1, seed=SEED, data_seed=SEED, logging_steps=1, save_strategy="no",
    batch_sampler=BatchSamplers.NO_DUPLICATES, report_to="none", use_cpu=True)
log = []
class Keep(TrainerCallback):
    def on_log(self, a, state, control, logs=None, **k):
        if logs and "loss" in logs: log.append((state.global_step, round(state.epoch, 2), round(logs["loss"], 3)))
t0 = time.perf_counter()
trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=pairs, loss=loss, callbacks=[Keep()])
trainer.train()
secs = time.perf_counter() - t0
after = {"test": metrics(ranks(model, pages, test)), "ep09": metrics(ranks(model, pages, easy)),
         "train": metrics(ranks(model, pages, train))}
model.save(str(HERE / OUT))
json.dump({"epochs": EPOCHS, "lr": LR, "secs": round(secs, 1), "log": log, "before": before, "after": after},
          open(HERE / f"{OUT}.json", "w"), indent=1)
print(json.dumps({"epochs": EPOCHS, "lr": LR, "secs": round(secs, 1), "before": before, "after": after}))
print("loss first/last", log[:3], log[-3:])
