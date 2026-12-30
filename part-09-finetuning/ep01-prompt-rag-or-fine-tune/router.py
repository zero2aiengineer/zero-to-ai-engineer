"""Quick baseline router: MiniLM embeddings + logistic regression (local)."""
import json, os, re, time, pathlib
os.environ["HF_HUB_OFFLINE"] = "1"
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit

SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
rows = [json.loads(l) for l in (SHARED / "messages.jsonl").open()]

def norm(t):                     # drop case, punctuation, greetings
    t = re.sub(r"[^a-z0-9 -]", "", t.lower())
    t = re.sub(r"^hi |thanks$", "", t).strip()
    return t

def template(t):                 # hide order ids, books, countries
    t = re.sub(r"bk-\d+", "<o>", norm(t))
    for b in ["the quiet garden", "maps of the sea", "python for beginners",
              "a year of soups", "the lighthouse keeper", "stars over lisbon",
              "small habits", "the clockmaker"]:
        t = t.replace(b, "<b>")
    for c in ["france", "spain", "ireland", "germany", "canada", "japan"]:
        t = t.replace(c, "<c>")
    return t

seen, uniq = set(), []
for r in rows:
    k = norm(r["text"])
    if k not in seen:
        seen.add(k); uniq.append(r)

texts = [r["text"] for r in uniq]
labels = [r["label"] for r in uniq]
groups = [template(t) for t in texts]
split = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=9)
tr, te = next(split.split(texts, labels, groups))

enc = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
X = enc.encode(texts, batch_size=64)

def main():
    print("messages", len(rows), "unique", len(uniq), "templates", len(set(groups)))
    print("train", len(tr), "test", len(te),
          "shared templates", len({groups[i] for i in tr} & {groups[i] for i in te}))
    t0 = time.perf_counter()
    clf = LogisticRegression(max_iter=1000,
                             random_state=9)
    clf.fit(X[tr], [labels[i] for i in tr])
    fit_s = time.perf_counter() - t0
    acc = clf.score(X[te], [labels[i] for i in te])
    print("fit seconds", round(fit_s, 3), "test accuracy", round(acc, 3))
    msgs = [r["text"] for r in rows]
    t0 = time.perf_counter()
    pred = clf.predict(enc.encode(msgs, batch_size=64))
    s = time.perf_counter() - t0
    print("route 600:", round(s, 2), "s,", round(1000 * s / len(msgs), 1), "ms each")
    one = time.perf_counter(); clf.predict(enc.encode(["Is Small Habits in stock?"])); 
    print("one message ms", round(1000 * (time.perf_counter() - one), 1))
    wrong = [(texts[i], labels[i], p) for i, p in zip(te, clf.predict(X[te])) if p != labels[i]]
    print("wrong", len(wrong)); [print(" ", w) for w in wrong[:8]]

if __name__ == "__main__":
    main()
