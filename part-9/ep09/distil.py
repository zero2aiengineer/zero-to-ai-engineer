"""Fine-tuning #9: distil a 6-layer reranker (teacher) into a 2-layer one (student) on Bookshop Helper help pages.
Cached models only (HF_HUB_OFFLINE=1). CPU, seeded. Local, one machine."""
import os, sys, json, time, copy, pathlib, statistics as stx
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
os.environ["HF_HUB_OFFLINE"] = "1"
import torch, torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from scipy.stats import spearmanr
from common import load_split, SHARED
torch.manual_seed(9); torch.set_num_threads(8)
TEACHER = "cross-encoder/ms-marco-MiniLM-L6-v2"
SMALL = "cross-encoder/ms-marco-MiniLM-L2-v2"
OUT = pathlib.Path("ckpt"); OUT.mkdir(exist_ok=True)

def pages():
    ps = []
    for f in sorted((SHARED / "help").glob("*.md")):
        head, body = f.read_text().split("---\n")[1:3]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        ps.append((meta["id"], meta["title"] + ". " + body.strip()))
    return ps
PAGES = pages()
train, test = load_split()                      # messages: 139 train / 41 test, split by template (ep 3-4)
import random
QS = json.load(open(pathlib.Path(__file__).resolve().parent / "questions.json"))
PID = [p for p, _ in PAGES]
def page_split():
    """6 made-up questions per help page: 4 train, 2 test (seed 9). The right page is kept only for checking."""
    rng = random.Random(9); tr, te = [], []
    for pid in PID:
        qs = QS[pid][:]; rng.shuffle(qs)
        tr += [(q, pid) for q in qs[:4]]; te += [(q, pid) for q in qs[4:]]
    return tr, te
tok = AutoTokenizer.from_pretrained(TEACHER)

def score(model, qs, bs=64):
    """Raw scores (logits), one row per question, one column per help page."""
    pairs = [(q, p) for q in qs for _, p in PAGES]
    out = []
    with torch.no_grad():
        for i in range(0, len(pairs), bs):
            a, b = zip(*pairs[i:i + bs])
            enc = tok(list(a), list(b), padding=True, truncation=True, max_length=128, return_tensors="pt")
            out.append(model(**enc).logits.squeeze(-1))
    return torch.cat(out).view(len(qs), len(PAGES))

def agree(s, t):
    rho = stx.mean(spearmanr(a, b).statistic for a, b in zip(s.tolist(), t.tolist()))
    top1 = int((s.argmax(1) == t.argmax(1)).sum())
    return round(rho, 3), top1

def right(s, gold): return int(sum(PID[i] == g for i, g in zip(s.argmax(1).tolist(), gold)))

def nparams(m): return sum(p.numel() for p in m.parameters())

def size_mb(m, name):
    m.save_pretrained(OUT / name); return round((OUT / name / "model.safetensors").stat().st_size / 1e6, 1)

def per_query_ms(m, qs, reps=3):
    """Score one question against all 20 pages; median over questions and repeats."""
    ts = []
    with torch.no_grad():
        score(m, qs[:3])                         # warm-up
        for _ in range(reps):
            for q in qs:
                t0 = time.perf_counter(); score(m, [q]); ts.append(time.perf_counter() - t0)
    return round(stx.median(ts) * 1000, 1)

def distil(student, T_tr, qs, loss="mse", temp=2.0, epochs=4, lr=5e-5, bs=32):
    """Train the student to match the teacher's scores on (question, page) pairs. No labels used."""
    student.train(); opt = torch.optim.AdamW(student.parameters(), lr=lr)
    g = torch.Generator().manual_seed(9); log = []
    for ep in range(epochs):
        order = torch.randperm(len(qs), generator=g).tolist(); tot = 0
        for i in range(0, len(order), bs // 4):      # a few questions per step, all 20 pages each
            idx = order[i:i + bs // 4]
            s = score_grad(student, [qs[j] for j in idx]); t = T_tr[idx]
            if loss == "mse": l = F.mse_loss(s, t)
            elif loss == "mse0":  # match logits after zero-meaning each question's 20 scores (Hinton et al. 2015, 2.1)
                l = F.mse_loss(s - s.mean(1, keepdim=True), t - t.mean(1, keepdim=True))
            else:  # KL between softened distributions over the 20 pages, times T^2 (Hinton et al. 2015)
                l = F.kl_div(F.log_softmax(s / temp, 1), F.softmax(t / temp, 1), reduction="batchmean") * temp ** 2
            opt.zero_grad(); l.backward(); opt.step(); tot += l.item() * len(idx)
        log.append(round(tot / len(qs), 3))
    student.eval(); return log

def score_grad(model, qs):
    pairs = [(q, p) for q in qs for _, p in PAGES]; a, b = zip(*pairs)
    enc = tok(list(a), list(b), padding=True, truncation=True, max_length=128, return_tensors="pt")
    return model(**enc).logits.squeeze(-1).view(len(qs), len(PAGES))

if __name__ == "__main__":
    which = sys.argv[1]; loss = sys.argv[2] if len(sys.argv) > 2 else "mse"
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 6; lr = float(sys.argv[4]) if len(sys.argv) > 4 else 5e-5
    ptr, pte = page_split()
    qtr = [q for q, _ in ptr] + [r["text"] for r in train]      # transfer set: no page labels used
    qte = [q for q, _ in pte]; gold = [g for _, g in pte]
    teacher = AutoModelForSequenceClassification.from_pretrained(TEACHER).eval()
    t0 = time.perf_counter(); T_tr = score(teacher, qtr); tt = time.perf_counter() - t0
    T_te = score(teacher, qte)
    res = {"which": which, "loss": loss, "epochs": epochs, "lr": lr, "transfer_q": len(qtr), "transfer_pairs": len(qtr) * len(PAGES),
           "test_q": len(qte), "pages": len(PAGES), "teacher_label_s": round(tt, 1), "teacher_right": right(T_te, gold)}
    if which == "teacher":
        res.update(params=nparams(teacher), mb=size_mb(teacher, "teacher"), ms=per_query_ms(teacher, qte),
                   example=[qte[0], [round(x, 2) for x in T_te[0].tolist()]])
    else:
        if which == "l2":
            student = AutoModelForSequenceClassification.from_pretrained(SMALL).eval()
        else:   # build a tiny student: keep 2 of the teacher's 6 layers (plus its embeddings and score head)
            keep = [int(c) for c in which[3:]]       # e.g. "cut01" -> layers 0 and 1
            student = copy.deepcopy(teacher)
            student.bert.encoder.layer = torch.nn.ModuleList(student.bert.encoder.layer[i] for i in keep)
            student.config.num_hidden_layers = len(keep); student.eval()
        S0 = score(student, qte); res["before"] = agree(S0, T_te); res["before_right"] = right(S0, gold)
        res["before_example"] = [round(x, 2) for x in S0[0].tolist()]
        t0 = time.perf_counter(); res["loss_log"] = distil(student, T_tr, qtr, loss=loss, epochs=epochs, lr=lr); res["train_s"] = round(time.perf_counter() - t0, 1)
        S_te = score(student, qte)
        res["after"] = agree(S_te, T_te); res["after_right"] = right(S_te, gold)
        res["after_example"] = [round(x, 2) for x in S_te[0].tolist()]
        res.update(params=nparams(student), mb=size_mb(student, f"{which}_{loss}"), ms=per_query_ms(student, qte))
        res["mismatch"] = [(qte[i], PID[a], PID[b]) for i, (a, b) in enumerate(zip(S_te.argmax(1).tolist(), T_te.argmax(1).tolist())) if a != b]
    print(json.dumps(res))
