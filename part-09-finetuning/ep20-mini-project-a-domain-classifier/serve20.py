"""Step 6: serve the router on 127.0.0.1 with FastAPI. Unsure messages are sent to a human."""
import os, json, pathlib, time, warnings
os.environ["HF_HUB_OFFLINE"] = "1"; warnings.filterwarnings("ignore")
import torch
from fastapi import FastAPI
from pydantic import BaseModel, Field
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from torchao.quantization import quantize_, Int8WeightOnlyConfig
torch.set_num_threads(4)
HERE = pathlib.Path(__file__).parent; SRC = HERE / "router_fp32"
THRESHOLD = json.load(open(HERE / "threshold.json"))["threshold"]   # 0.75, picked on training folds
tok = AutoTokenizer.from_pretrained(SRC)
model = AutoModelForSequenceClassification.from_pretrained(SRC).eval()
if os.environ.get("QUANT", "1") == "1":
    quantize_(model, Int8WeightOnlyConfig())                         # int8 Linear weights
LABELS = model.config.id2label
app = FastAPI()

class Message(BaseModel):
    text: str = Field(min_length=1, max_length=500)

@app.post("/route")
def route(m: Message):
    t0 = time.perf_counter()
    with torch.no_grad():
        x = tok(m.text, truncation=True, max_length=128, return_tensors="pt")
        p = torch.softmax(model(**x).logits, -1)[0]
    conf, i = p.max().item(), p.argmax().item()
    return {"label": LABELS[i], "confidence": round(conf, 3),
            "route": "auto" if conf >= THRESHOLD else "human",
            "model_ms": round((time.perf_counter() - t0) * 1000, 2)}

@app.get("/health")
def health():
    return {"ok": True, "threshold": THRESHOLD}
