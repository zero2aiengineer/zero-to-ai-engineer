"""Episode 11: quantise the merged router for inference on CPU. File size, ms per message
(local, one machine), accuracy on the held-out test (47) and hard set (42), answers changed vs fp32."""
import os, sys, json, pathlib, time, statistics, warnings, io, shutil
os.environ["HF_HUB_OFFLINE"] = "1"
warnings.filterwarnings("ignore")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
from data import texts, y, te, LABELS
from transformers import AutoModelForSequenceClassification, AutoTokenizer, BitsAndBytesConfig
from torchao.quantization import quantize_, Int8WeightOnlyConfig, Int8DynamicActivationInt8WeightConfig
HERE = pathlib.Path(__file__).parent; SRC = HERE / "router_fp32"
hard = [json.loads(l) for l in (pathlib.Path(__file__).resolve().parents[1] / "shared/hard_test_ep10.jsonl").open()]
T = [texts[i] for i in te]; TY = [y[i] for i in te]
H = [h["text"] for h in hard]; HY = [LABELS.index(h["label"]) for h in hard]
tok = AutoTokenizer.from_pretrained(SRC)
torch.set_num_threads(4); torch.manual_seed(9)
def load(): return AutoModelForSequenceClassification.from_pretrained(SRC).eval()

def file_mb(m, bnb):
    if bnb:
        d = HERE / "tmp_bnb"; shutil.rmtree(d, ignore_errors=True); m.save_pretrained(d)
        n = sum(f.stat().st_size for f in d.glob("*.safetensors")); shutil.rmtree(d); return n / 1e6
    buf = io.BytesIO(); torch.save(m.state_dict(), buf); return buf.tell() / 1e6

@torch.no_grad()
def predict(m, xs): return [m(**tok([x], return_tensors="pt")).logits.argmax(1).item() for x in xs]

@torch.no_grad()
def speed(m):
    xs = T + H
    for x in xs[:20]: m(**tok([x], return_tensors="pt"))
    ms = []
    for _ in range(5):
        for x in xs:
            b = tok([x], return_tensors="pt"); t0 = time.perf_counter(); m(**b); ms.append((time.perf_counter() - t0) * 1000)
    b = tok(xs, padding=True, return_tensors="pt"); bt = []
    for _ in range(5):
        t0 = time.perf_counter(); m(**b); bt.append((time.perf_counter() - t0) * 1000 / len(xs))
    return statistics.median(ms), statistics.median(bt)

R = {}; P = {}
def run(name, m, bnb=False):
    pt, ph = predict(m, T), predict(m, H); P[name] = pt + ph
    one, batch = speed(m)
    R[name] = dict(mb=round(file_mb(m, bnb), 1), ms1=round(one, 2), ms_batch=round(batch, 2),
                   test=sum(a == b for a, b in zip(pt, TY)), hard=sum(a == b for a, b in zip(ph, HY)),
                   changed=sum(a != b for a, b in zip(P[name], P["fp32"])) if "fp32" in P else 0)
    print(f"{name:<16}", R[name], flush=True)

run("fp32", load())
run("fp16", load().half())
run("bf16", load().to(torch.bfloat16))
m = load(); quantize_(m, Int8WeightOnlyConfig()); run("int8 weight-only", m)
m = load(); quantize_(m, Int8DynamicActivationInt8WeightConfig()); run("int8 dynamic", m)
torch.backends.quantized.engine = "qnnpack"
run("quantize_dynamic", torch.ao.quantization.quantize_dynamic(load(), {torch.nn.Linear}, dtype=torch.qint8))
for nm, cfg in [("LLM.int8 t=6", BitsAndBytesConfig(load_in_8bit=True, llm_int8_threshold=6.0)),
                ("int8 t=0", BitsAndBytesConfig(load_in_8bit=True, llm_int8_threshold=0.0)),
                ("nf4", BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16))]:
    m = AutoModelForSequenceClassification.from_pretrained(SRC, quantization_config=cfg, device_map="cpu").eval()
    run(nm, m, bnb=True)
json.dump(R, open(HERE / "eval.json", "w"), indent=1); json.dump(P, open(HERE / "eval_preds.json", "w"))
