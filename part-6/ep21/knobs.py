"""Turn one knob, re-measure. Bookshop Helper, local, one machine."""
from functools import lru_cache
import sentence_transformers as st
from stages import qs, ids, retrieve, prompt_tokens, rerank, ce
from stages import vector_search, embed_query, ms, bi, count, build
from cost import per_day, vector_bytes
from chunk import by_size


def try_k(k):
    found = sum(any(ids[i] in x["gold"] for i in retrieve(x["question"], k))
                for x in qs)
    tok = round(sum(prompt_tokens(x["question"], k) for x in qs) / len(qs))
    print(f"k={k}  found {found}/12  {tok:3} tokens  USD {per_day(tok)}/day")


terms = open("terms-of-sale.md").read().split("---", 2)[2].strip()
tq = "Can I return a signed copy?"


def try_chunks(size):
    ch = by_size(terms, size)
    C = bi.encode(ch)
    top = bi.similarity(bi.encode(tq), C)[0].argsort(descending=True)[:2]
    got = [ch[i] for i in top.tolist()]
    tok = count(build(tq, [{"title": "Terms of sale", "text": c} for c in got]))
    hit = any("Signed copies can be" in c for c in got)
    print(f"{size:3} words {len(ch):2} vectors {vector_bytes(len(ch)):5} B"
          f" {tok:4} tokens" + ("" if hit else "  answer missed"))


small = st.CrossEncoder("cross-encoder/ms-marco-MiniLM-L2-v2", device="cpu")


def compare(q):
    top = vector_search(embed_query(q))
    for name, m in (("L6", ce), ("L2", small)):
        first = sum(ids[rerank(x["question"],
                               vector_search(embed_query(x["question"])), m)[0]]
                    in x["gold"] for x in qs)
        print(f"{name} reranker: {first}/12 first, {ms(lambda: rerank(q, top, m)):5.2f} ms")


cached = lru_cache(maxsize=10_000)(embed_query)
