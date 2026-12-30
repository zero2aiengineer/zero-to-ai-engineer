"""Speed per query (one question scored against all 20 help pages), teacher vs students, one process, CPU.
Also parameter counts split into the word table (embeddings) and the layers. Local, one machine."""
import sys, pathlib, json, time, statistics as stx
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from distil import *
names = {"teacher (6 layers)": TEACHER, "student (2 layers, ours)": "ckpt/cut01_mse0", "MiniLM-L2-v2 (as published)": SMALL}
qte = [q for q, _ in page_split()[1]]
for label, path in names.items():
    m = AutoModelForSequenceClassification.from_pretrained(path).eval()
    emb = sum(p.numel() for p in m.bert.embeddings.parameters())
    lay = sum(p.numel() for p in m.bert.encoder.parameters())
    ms = per_query_ms(m, qte, reps=5)
    print(json.dumps({"model": label, "layers": m.config.num_hidden_layers, "params": nparams(m), "embeddings": emb, "layers_params": lay,
                      "other": nparams(m) - emb - lay, "ms_per_query": ms}))
