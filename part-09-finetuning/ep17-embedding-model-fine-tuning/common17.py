"""Shared bits for episode 17: help pages, the question split, retrieval scores."""
import json, os, pathlib, random, re
os.environ["HF_HUB_OFFLINE"] = "1"
HERE = pathlib.Path(__file__).resolve().parent
CODE = pathlib.Path(os.environ.get("P9CODE", str(pathlib.Path(__file__).resolve().parents[1])))
BASE = "sentence-transformers/all-MiniLM-L6-v2"

def load_pages():
    out = {}
    for p in sorted((CODE / "shared/help").glob("*.md")):
        m = re.match(r"---\n(.*?)\n---\n(.*)", p.read_text(), re.S)
        meta = dict(l.split(": ", 1) for l in m.group(1).splitlines())
        out[meta["id"]] = meta["title"] + ". " + m.group(2).strip().replace("\n", " ")
    return out

def split17():
    """10 questions per page, written for ep 17: 6 to train, 4 to test, per page, seed 17."""
    Q = json.load(open(HERE / "questions17.json"))
    rng = random.Random(17); train, test = [], []
    for pid, qs in Q.items():
        qs = qs[:]; rng.shuffle(qs)
        train += [(q, pid) for q in qs[:6]]; test += [(q, pid) for q in qs[6:]]
    return train, test

def ep09():
    Q = json.load(open(CODE / "ep09-distillation-small-model-big-teacher/questions.json"))
    return [(q, pid) for pid, qs in Q.items() for q in qs]

def ranks(model, pages, items):
    ids = list(pages)
    P = model.encode([pages[i] for i in ids], normalize_embeddings=True, convert_to_tensor=True)
    E = model.encode([q for q, _ in items], normalize_embeddings=True, convert_to_tensor=True)
    S = (E @ P.T).cpu()
    out = []
    for (q, pid), s in zip(items, S):
        order = [ids[j] for j in s.argsort(descending=True).tolist()]
        out.append({"q": q, "page": pid, "rank": order.index(pid) + 1, "top3": order[:3],
                    "score": round(float(s[ids.index(pid)]), 3)})
    return out

def metrics(rs):
    n = len(rs)
    return {"n": n, "r1": round(sum(r["rank"] == 1 for r in rs) / n, 3),
            "r3": round(sum(r["rank"] <= 3 for r in rs) / n, 3),
            "mrr": round(sum(1 / r["rank"] for r in rs) / n, 3)}
