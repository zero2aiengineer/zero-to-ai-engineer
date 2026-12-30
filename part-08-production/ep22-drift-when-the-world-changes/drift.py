"""Drift checks for Production #22: topic mix, chi-square, embedding centroids,
and stale help pages. Runs locally; the embedding model is read from the local
cache only (HF_HUB_OFFLINE=1)."""
import json, random
import numpy as np
from scipy.stats import chi2_contingency
from pages import read_pages

TOPICS = ["delivery", "returns", "orders", "other"]


def questions(db, week):
    return [q for (q,) in db.execute(
        "SELECT question FROM questions WHERE week = ? ORDER BY rowid", (week,))]


def topic_mix(db):
    """Share of each topic per week, rounded."""
    out = {}
    for w in ("base", "now"):
        rows = dict(db.execute("SELECT topic, COUNT(*) FROM questions"
                               " WHERE week = ? GROUP BY topic", (w,)))
        n = sum(rows.values())
        out[w] = {t: round(rows.get(t, 0) / n, 2) for t in TOPICS}
    return out


def counts(db):
    """2 x 4 table: rows = weeks, columns = topics."""
    return [[db.execute("SELECT COUNT(*) FROM questions WHERE week = ? AND topic = ?",
                        (w, t)).fetchone()[0] for t in TOPICS] for w in ("base", "now")]


def chi2(table):
    r = chi2_contingency(table)
    return round(float(r.statistic), 1), r.dof, float(f"{r.pvalue:.2g}")


_M = {}


def embed(texts):
    if "m" not in _M:
        from sentence_transformers import SentenceTransformer
        _M["m"] = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _M["m"].encode(texts, normalize_embeddings=True)


def cosine(u, v):
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))


def centroid_distance(a, b):
    """Cosine distance between the mean vectors of two sets of questions."""
    ca, cb = embed(a).mean(0), embed(b).mean(0)
    return round(1 - cosine(ca, cb), 3)


def split(qs, seed=22):
    """Two random halves of one week: the no-drift comparison."""
    qs = qs[:]
    random.Random(seed).shuffle(qs)
    return qs[: len(qs) // 2], qs[len(qs) // 2:]


def least_like(base, now, k=4):
    """This week's distinct questions least similar to anything in the baseline."""
    uniq = sorted(set(now))
    sims = embed(uniq) @ embed(base).T
    best = sims.max(1)
    order = np.argsort(best)[:k]
    return [(uniq[i], round(float(best[i]), 2)) for i in order]


def stale_pages(index_path, live_folder, as_of="9999"):
    """Pages changed or added after the index was built (up to as_of)."""
    idx = json.load(open(index_path))
    live = read_pages(live_folder)
    return sorted(p for p, v in live.items() if v["updated"] <= as_of
        and (p not in idx["pages"]
             or v["updated"] > idx["built"]))
