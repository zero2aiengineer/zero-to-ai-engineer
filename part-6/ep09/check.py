"""All 12 questions: rank of the gold page before (embeddings) and after reranking the top 10."""
import json
import sentence_transformers as st
from helpcentre import ids, texts, status, HELP
bi = st.SentenceTransformer("all-MiniLM-L6-v2")
ce = st.CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")
E = bi.encode(texts)
qs = [json.loads(l) for l in open(HELP.parent / "questions.jsonl")]

def search(q, k=10):
    s = bi.similarity(bi.encode(q), E)[0]
    return s.argsort(descending=True)[:k]

def rerank(q, top):
    sc = ce.predict([(q, texts[i]) for i in top])
    return [i for _, i in sorted(zip(sc.round(2), top))[::-1]]

def rank(order, gold):
    names = [ids[i] for i in order]
    return names.index(gold) + 1 if gold in names else None

for live_only in (False, True):
    print("live pages only" if live_only else "all pages")
    b1 = a1 = 0
    for x in qs:
        g = x["gold"][0]
        top = search(x["question"])
        if live_only:
            top = [i for i in top if status[i] == "live"]
        before, after = rank(top, g), rank(rerank(x["question"], top), g)
        b1 += before == 1; a1 += after == 1
        print(f"{x['id']} {g:<23}{before} → {after}")
        if x["id"] == "q03" and not live_only:
            sc = ce.predict([(x["question"], texts[i]) for i in top]).round(2)
            print("    q03 top 2 after:", sorted(zip([round(v, 2) for v in sc.tolist()], [ids[i] for i in top]))[::-1][:2])
    print(f"rank 1: {b1} of 12 before, {a1} of 12 after\n")
