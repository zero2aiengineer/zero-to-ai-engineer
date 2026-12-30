"""Pick epochs and learning rate on a validation slice of the TRAIN questions only (1 of 6 per page)."""
import json, sys, pathlib, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import torch
from datasets import Dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss
from sentence_transformers.sentence_transformer.training_args import BatchSamplers
from transformers.utils import logging as hl
from common17 import BASE, load_pages, split17, ranks, metrics, HERE
hl.set_verbosity_error(); torch.set_num_threads(4)
pages = load_pages(); train, _ = split17()
val = train[5::6]; fit = [x for i, x in enumerate(train) if i % 6 != 5]   # 20 val, 100 fit
res = []
for lr in [2e-5, 5e-5]:
    for ep in [1, 2, 4, 8]:
        torch.manual_seed(17); random.seed(17)
        m = SentenceTransformer(BASE, device="cpu")
        ds = Dataset.from_dict({"anchor": [q for q, _ in fit], "positive": [pages[p] for _, p in fit]})
        a = SentenceTransformerTrainingArguments(output_dir=str(HERE / "runs17"), num_train_epochs=ep,
            per_device_train_batch_size=16, learning_rate=lr, warmup_steps=0.1, seed=17, data_seed=17,
            save_strategy="no", batch_sampler=BatchSamplers.NO_DUPLICATES, report_to="none", use_cpu=True,
            disable_tqdm=True, logging_strategy="no")
        SentenceTransformerTrainer(model=m, args=a, train_dataset=ds, loss=MultipleNegativesRankingLoss(m)).train()
        r = {"lr": lr, "epochs": ep, **metrics(ranks(m, pages, val))}; res.append(r); print(r, flush=True)
m0 = SentenceTransformer(BASE, device="cpu"); print("base", metrics(ranks(m0, pages, val)))
json.dump(res, open(HERE / "pick17.json", "w"), indent=1)
