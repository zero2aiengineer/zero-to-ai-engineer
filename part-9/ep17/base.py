import json, pathlib, re, os
os.environ["HF_HUB_OFFLINE"]="1"
from sentence_transformers import SentenceTransformer
H = pathlib.Path(__file__).resolve().parents[1]
def page(p):
    t = p.read_text(); m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    meta = dict(l.split(": ",1) for l in m.group(1).splitlines())
    return meta["id"], meta["title"] + ". " + m.group(2).strip().replace("\n"," ")
pages = dict(page(p) for p in sorted((H/"shared/help").glob("*.md")))
import sys; Q = json.load(open(sys.argv[1]))
m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
ids = list(pages); P = m.encode([pages[i] for i in ids], normalize_embeddings=True)
r1=r3=mrr=0; n=0; ranks={}
for pid, qs in Q.items():
    E = m.encode(qs, normalize_embeddings=True)
    S = E @ P.T
    for q, s in zip(qs, S):
        order = [ids[j] for j in (-s).argsort()]
        r = order.index(pid)+1; ranks[q]=(pid,r,order[0])
        r1 += r==1; r3 += r<=3; mrr += 1/r; n+=1
print(n, r1/n, r3/n, mrr/n)
for q,(p,r,top) in ranks.items():
    if r>1: print(r, p, '|', top, '|', q)
