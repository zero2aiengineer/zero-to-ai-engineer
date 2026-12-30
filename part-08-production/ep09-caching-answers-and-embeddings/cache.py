"""Three caches for Bookshop Helper (Production #9). Stdlib + numpy only."""
import hashlib, re, time
import numpy as np


def normalise(q):
    q = re.sub(r"[^a-z0-9 ]", " ", q.lower())
    return " ".join(q.split())


class AnswerCache:
    """Exact-match cache: normalised question -> answer, with a TTL."""
    def __init__(self, ttl, clock=time.monotonic):
        self.ttl, self.clock = ttl, clock
        self.clear()

    def clear(self):
        self.d, self.hits, self.misses = {}, 0, 0

    def get(self, q):
        e = self.d.get(normalise(q))
        if e and self.clock() < e["expires"]:
            self.hits += 1
            return e["answer"]
        self.misses += 1
        return None

    def put(self, q, answer, pages=()):
        self.d[normalise(q)] = {"answer": answer, "pages": set(pages),
                                "expires": self.clock() + self.ttl}

    def drop_page(self, page_id):
        old = [k for k, e in self.d.items() if page_id in e["pages"]]
        for k in old:
            del self.d[k]
        return len(old)


class EmbedCache:
    """Same text is never embedded twice: sha256(model + text) -> vector."""
    def __init__(self, model, name):
        self.model, self.name, self.d = model, name, {}
        self.hits = self.misses = 0

    def embed(self, text):
        k = hashlib.sha256((self.name + "\n" + text).encode()).hexdigest()
        if k not in self.d:
            self.misses += 1
            self.d[k] = self.model.encode(text, normalize_embeddings=True)
        else:
            self.hits += 1
        return self.d[k]


class SemanticCache:
    """Nearest stored question; a hit if cosine >= threshold."""
    def __init__(self, embed, threshold):
        self.embed, self.threshold = embed, threshold
        self.clear()

    def clear(self):
        self.qs, self.vecs, self.answers, self.pages = [], [], [], []

    def get(self, q):
        if not self.vecs:
            return None, 0.0, None
        sims = np.array(self.vecs) @ self.embed(q)
        i = int(sims.argmax())
        score = round(float(sims[i]), 3)
        if score >= self.threshold:
            return self.answers[i], score, self.qs[i]
        return None, score, self.qs[i]

    def put(self, q, answer, pages=()):
        self.qs.append(q); self.vecs.append(self.embed(q))
        self.answers.append(answer); self.pages.append(set(pages))

    def drop_page(self, page_id):
        keep = [i for i, p in enumerate(self.pages) if page_id not in p]
        n = len(self.qs) - len(keep)
        for name in ("qs", "vecs", "answers", "pages"):
            setattr(self, name, [getattr(self, name)[i] for i in keep])
        return n


class Clock:
    """A clock we can move forward by hand, for testing TTLs."""
    t = 0.0

    def __call__(self):
        return self.t
