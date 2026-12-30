"""Replay every line shown in the film through Python's own interactive console.
Bookshop Helper router with Hugging Face Datasets + Trainer. Made-up data, cached model only, seeded, CPU."""
import code, contextlib, io, os, sys, time
os.environ["HF_HUB_OFFLINE"] = "1"              # local cache only, nothing downloaded
os.chdir(os.path.dirname(os.path.abspath(__file__)))
con = code.InteractiveConsole()
def say(line):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        con.push(line)
    print(("... " if line.startswith(" ") or line == "" else ">>> ") + line)
    if buf.getvalue(): print(buf.getvalue(), end="")
def run(block):                                  # a code card: run its lines as typed
    for l in block.strip("\n").split("\n"): say(l)
    say("")
quiet = lambda s: con.push(s)
for s in ["import numpy as np", "from datasets import load_dataset", "from sklearn.metrics import f1_score",
          "from transformers import (AutoModelForSequenceClassification, AutoTokenizer, DataCollatorWithPadding, EarlyStoppingCallback, Trainer, TrainingArguments, pipeline, set_seed)",
          'NAME = "sentence-transformers/all-MiniLM-L6-v2"',
          'LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]']: quiet(s)

print("## dataset")
run('''files = {"train": "train.jsonl",
         "validation": "validation.jsonl",
         "test": "test.jsonl"}
ds = load_dataset("json", data_files=files)''')
for l in ['{k: v.num_rows for k, v in ds.items()}', 'ds["train"][0]["text"]', 'ds["train"][0]', 'ds["train"].features']: say(l)

print("## map")
run('''tok = AutoTokenizer.from_pretrained(NAME)
label2id = {l: i for i, l in enumerate(LABELS)}
def prep(batch):
    enc = tok(batch["text"], truncation=True)
    enc["label"] = [label2id[l]
                    for l in batch["label"]]
    return enc''')
quiet('import datasets; datasets.disable_progress_bars()')
say('ds = ds.map(prep, batched=True)')
for l in ['ds["train"][0]["input_ids"]', 'tok.decode(ds["train"][0]["input_ids"])', 'ds["train"][0]["label"]',
          '[len(x) for x in ds["train"][:4]["input_ids"]]', 'tok.model_max_length']: say(l)

print("## model")
run('''id2label = {i: l for l, i in label2id.items()}
set_seed(9)
Auto = AutoModelForSequenceClassification
model = Auto.from_pretrained(
    NAME, num_labels=6,
    id2label=id2label, label2id=label2id)''')
for l in ['type(model).__name__', 'model.classifier', 'model.config.id2label[1]',
          'f"{sum(p.numel() for p in model.parameters()):,}"']: say(l)

print("## args")
run('''args = TrainingArguments(
    output_dir="runs",
    learning_rate=1e-4,
    num_train_epochs=20,
    per_device_train_batch_size=16,
    eval_strategy="epoch",
    save_strategy="epoch",
    logging_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="accuracy",
    save_total_limit=2,
    seed=9,
    use_cpu=True, report_to="none",
    disable_tqdm=True)''')
for l in ['args.lr_scheduler_type', 'args.weight_decay', 'args.device']: say(l)

print("## trainer")
run('''def compute_metrics(p):
    pred = p.predictions.argmax(-1)
    y = p.label_ids
    acc = (pred == y).mean()
    f1 = f1_score(y, pred, average="macro")
    return {"accuracy": round(float(acc), 3),
            "macro_f1": round(float(f1), 3)}''')
run('''trainer = Trainer(
    model=model, args=args,
    train_dataset=ds["train"],
    eval_dataset=ds["validation"],
    processing_class=tok,
    data_collator=DataCollatorWithPadding(tok),
    compute_metrics=compute_metrics,
    callbacks=[EarlyStoppingCallback(
        early_stopping_patience=3)])''')

print("## train")
quiet("import time, os")
quiet("t0 = time.perf_counter()")
say("out = trainer.train()")
quiet("dt = time.perf_counter() - t0")
print(f"[train time: {con.locals['dt']:.1f} s, local, one machine, CPU]")
for l in ['out.global_step, round(out.metrics["epoch"])', 'trainer.state.best_model_checkpoint',
          'trainer.state.best_metric', 'sorted(os.listdir("runs"))',
          '[(round(h["epoch"]), h["eval_accuracy"]) for h in trainer.state.log_history if "eval_accuracy" in h]',
          '[(round(h["epoch"]), round(h["loss"], 3)) for h in trainer.state.log_history if "loss" in h]']: say(l)

print("## test")
run('''m = trainer.evaluate(ds["test"],
        metric_key_prefix="test")''')
for l in ['m["test_accuracy"], m["test_macro_f1"]', 'round(m["test_loss"], 3)']: say(l)

print("## save")
say('trainer.model is model')
say('model.save_pretrained("router-model")')
say('_ = tok.save_pretrained("router-model")')
quiet("import os, json")
for l in ['saved = sorted(os.listdir("router-model"))', 'print(*saved, sep="\\n")',
          'round(os.path.getsize("router-model/model.safetensors") / 1e6, 1)',
          'json.load(open("router-model/config.json"))["id2label"]']: say(l)

print("## pipeline")
run('''router = pipeline("text-classification",
                  model="router-model",
                  device="cpu")''')
for l in ['router("Has BK-1003 shipped yet?")', 'router("Do you deliver on Saturdays?")', 'router("Can I preorder Small Habits?")',
          'router("my card was charged twice")', 'router("how do i change my email address")']: say(l)

print("## misses")
quiet('test_rows = [json.loads(l) for l in open("test.jsonl")]')
quiet('said = router([r["text"] for r in test_rows])')
say('wrong = [(r["text"], r["label"], s["label"]) for r, s in zip(test_rows, said) if s["label"] != r["label"]]')
say('len(wrong)')
quiet('from collections import Counter')
say('Counter((w[1], w[2]) for w in wrong).most_common()')
say('wrong')
say('sum(s["label"] == r["label"] for r, s in zip(test_rows, said)) / len(test_rows)')
