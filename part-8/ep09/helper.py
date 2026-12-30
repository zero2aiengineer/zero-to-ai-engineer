"""Bookshop Helper on 127.0.0.1:8859 (Production #9): POST /ask {"question"}.
Retrieval: top-1 help page by embedding (all-MiniLM-L6-v2, local).
Model: the local stub on 127.0.0.1:8809 (example replies, no real model)."""
import json, os, pathlib, re, textwrap, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
from sentence_transformers import SentenceTransformer
from cache import normalise, AnswerCache, EmbedCache, SemanticCache, Clock

MODEL = os.environ["MODEL"]          # pick a current model ID from the models page
HELP = pathlib.Path(__file__).parent / "help"
client = anthropic.Anthropic(base_url="http://127.0.0.1:8809",
                             api_key=os.environ.get("ANTHROPIC_API_KEY", "stub"))
mini = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
emb = EmbedCache(mini, "all-MiniLM-L6-v2")
answers = AnswerCache(ttl=3600)
sem = SemanticCache(emb.embed, 0.8)
MODE = "none"
calls = {"model": 0, "in": 0, "out": 0}


def load_pages():
    pages = {}
    for p in sorted(HELP.glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived" or meta.get("audience") == "staff":
            continue
        pages[meta["id"]] = {"meta": meta, "text": body.strip()}
    return pages


def retrieve(q):
    pages = load_pages()
    qv = emb.embed(q)
    best = max(pages, key=lambda i: float(emb.embed(pages[i]["text"]) @ qv))
    return best, pages[best]["text"]


def ask_model(q):
    page_id, text = retrieve(q)
    r = client.messages.create(model=MODEL, max_tokens=200, messages=[
        {"role": "user", "content": f"PAGE {page_id}: {text}\nQUESTION: {q}"}])
    calls["model"] += 1
    calls["in"] += r.usage.input_tokens
    calls["out"] += r.usage.output_tokens
    return r.content[0].text, page_id


def use(mode, threshold=0.8, ttl=3600):
    global MODE
    MODE = mode
    calls.update(model=0, out=0, **{"in": 0})
    answers.ttl, sem.threshold = ttl, threshold
    answers.clear(); sem.clear()


def answer(q):
    if MODE in ("exact", "semantic"):
        a = answers.get(q)
        if a:
            return {"answer": a, "cache": "exact"}
    if MODE == "semantic":
        a, score, near = sem.get(q)
        if a:
            return {"answer": a, "cache": "semantic", "score": score, "near": near}
    a, page = ask_model(q)
    if MODE != "none":
        answers.put(q, a, [page])
        if MODE == "semantic":
            sem.put(q, a, [page])
    return {"answer": a, "cache": "miss", "page": page}


def edit_page(page_id, old, new, updated="2026-12-24"):
    """Change a help page (our local copy), as a writer would."""
    p = HELP / f"{page_id}.md"
    text = p.read_text().replace(old, new)
    text = re.sub(r"updated: \S+", "updated: " + updated, text)
    p.write_text(text)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["content-length"])))["question"]
        data = json.dumps(answer(q)).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def serve():
    use("none")
    srv = ThreadingHTTPServer(("127.0.0.1", 8859), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def post(q):
    req = urllib.request.Request("http://127.0.0.1:8859/ask",
                                 json.dumps({"question": q}).encode(),
                                 {"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


def page_changed(page_id):
    """Invalidate: drop every cached answer built from this page."""
    return answers.drop_page(page_id) + sem.drop_page(page_id)


def run(stream):
    return [post(q) for q, _ in stream]


def fresh(q):
    """What a miss would answer now (retrieval + the stub's rule), no model call."""
    return re.search(r"(.+?\.)", retrieve(q)[1]).group(1)


def wrong(stream, res):
    return [(q, r) for (q, _), r in zip(stream, res)
            if r["cache"] == "semantic" and r["answer"] != fresh(q)]


def secs(t):
    return round(time.perf_counter() - t, 1)


def ms(t):
    return round((time.perf_counter() - t) * 1000)


def show(s):
    print(textwrap.fill(s, 46))


def usd():
    """MADE-UP prices: USD 1.80 per million input tokens, USD 9.00 per million
    output tokens (check the provider's pricing page). Example token counts."""
    return round(calls["in"] * 1.80 / 1e6 + calls["out"] * 9.00 / 1e6, 4)
