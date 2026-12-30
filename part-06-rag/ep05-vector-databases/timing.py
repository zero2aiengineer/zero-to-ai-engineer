"""Exact search (compare with every vector) versus Chroma's HNSW index,
on 100,000 made-up vectors in 1,000 clusters. Times depend on the machine."""
import time, numpy as np, chromadb

rng = np.random.default_rng(0)
N, D, Q, K = 100_000, 384, 100, 10


def unit(x):
    return (x / np.linalg.norm(x, axis=1, keepdims=True)).astype(np.float32)


centres = unit(rng.standard_normal((1000, D)))
data = unit(centres[rng.integers(0, 1000, N)] + 0.07 * rng.standard_normal((N, D)))
qs = unit(centres[rng.integers(0, 1000, Q)] + 0.07 * rng.standard_normal((Q, D)))

t = time.perf_counter()
exact = [np.argsort(-(data @ q))[:K] for q in qs]
print(f"exact, every vector: {(time.perf_counter() - t) / Q * 1000:.1f} ms per query")

client = chromadb.Client()
ids = [str(i) for i in range(N)]
for ef in (10, 100):
    col = client.create_collection(f"r{ef}", configuration={"hnsw": {"space": "cosine", "ef_search": ef}})
    t = time.perf_counter()
    for s in range(0, N, 5000):
        col.add(ids=ids[s:s + 5000], embeddings=data[s:s + 5000])
    build = time.perf_counter() - t
    col.query(query_embeddings=qs[:1], n_results=K)  # warm-up
    t = time.perf_counter()
    got = [col.query(query_embeddings=qs[i:i + 1], n_results=K)["ids"][0] for i in range(Q)]
    ms = (time.perf_counter() - t) / Q * 1000
    rec = np.mean([len(set(map(int, g)) & set(e.tolist())) / K for g, e in zip(got, exact)])
    print(f"HNSW ef_search={ef}: {ms:.2f} ms per query, recall@{K} {rec:.2f}, build {build:.0f} s")
