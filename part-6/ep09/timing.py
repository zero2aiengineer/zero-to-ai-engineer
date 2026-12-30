"""Measured time per query on this machine (local). Median of 20 runs per question, 12 questions."""
import json, statistics, sys, time, platform, subprocess
import sentence_transformers as st
from helpcentre import texts, HELP
device = sys.argv[1] if len(sys.argv) > 1 else None
bi = st.SentenceTransformer("all-MiniLM-L6-v2", device=device)
ce = st.CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2", device=device)
E = bi.encode(texts)
qs = [json.loads(l)["question"] for l in open(HELP.parent / "questions.jsonl")]

def search(q, k=10):
    s = bi.similarity(bi.encode(q), E)[0]
    return s.argsort(descending=True)[:k]

def ms(f, runs=20):
    for _ in range(3):
        f()
    t = []
    for _ in range(runs):
        t0 = time.perf_counter(); f(); t.append(time.perf_counter() - t0)
    return statistics.median(t) * 1000

cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
print(f"local: {cpu}, device {bi.device}, Python {platform.python_version()}")
a = statistics.median(ms(lambda: search(q)) for q in qs)
b = statistics.median(ms(lambda p=[(q, texts[i]) for i in search(q)]: ce.predict(p)) for q in qs)
print(f"embedding search, top 10: {a:6.1f} ms")
print(f"rerank those 10 pages:    {b:6.1f} ms")
q = qs[10]
for n in (10, 100, 1000):
    pairs = [(q, texts[i % 20]) for i in range(n)]
    print(f"cross-encoder, {n:>4} pairs: {ms(lambda: ce.predict(pairs), runs=5):6.1f} ms")
