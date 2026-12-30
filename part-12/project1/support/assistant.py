"""The assistant: redact → hybrid search + rerank → (low confidence? hand off) → prompt → model → citation check.
The model call uses the real anthropic SDK. In this course it points at the local stub (stub.py):
replies are hand-written example replies. Key and base URL come from environment variables."""
import os
import anthropic
from .budget import PRICE_IN, PRICE_OUT, tokens
from .guard import MIN_SCORE, cite_ok, only_public, redact, unsafe
from .pages import load_pages
from .pages import PROJECT
from .stub import HANDOFF

SYSTEM = (PROJECT / "plan" / "system_prompt.txt").read_text().strip()   # planned in episode 1


def client():
    url = os.environ.get("ANTHROPIC_BASE_URL", "")
    assert url.startswith("http://127.0.0.1:"), "this course only talks to the local stub"
    return anthropic.Anthropic()          # reads ANTHROPIC_API_KEY (a placeholder) and ANTHROPIC_BASE_URL


def prompt(question, hits):
    pages = {}
    for h in hits:                        # group the retrieved sentences by page id, no repeats
        seen = pages.setdefault(h["page"], [])
        seen += [s for s in h["sents"] if s not in seen]
    blocks = "\n".join(f'<page id="{p}">{" ".join(s)}</page>' for p, s in pages.items())
    return f"{blocks}\n\nQuestion: {question}"


PAGE_TEXT = {p["id"]: p["text"] for p in load_pages()}


class Assistant:
    def __init__(self, index, k=3, min_score=None, output_guard=True):
        self.index, self.k, self.output_guard = index, k, output_guard
        self.min_score = MIN_SCORE if min_score is None else min_score
        self.model = os.environ["MODEL"]  # pick a current model ID from the provider's models page
        self.client = client()

    def generate(self, p):
        r = self.client.messages.create(model=self.model, max_tokens=200, system=SYSTEM,
                                        messages=[{"role": "user", "content": p}])
        return r.content[0].text

    def ask(self, question):
        q = redact(question)
        hits = self.index.search(q, self.k)
        assert only_public(hits)
        out = {"question": q, "hits": [h["id"] for h in hits], "top": hits[0]["score"],
               "tokens_in": 0, "tokens_out": 0}
        if hits[0]["score"] < self.min_score:
            return {**out, "reply": HANDOFF, "cite": None, "why": "low confidence"}
        p = prompt(q, hits)
        try:
            reply = self.generate(p)
        except anthropic.APIError:                      # the SDK has already retried (Part 8)
            return {**out, "reply": HANDOFF, "cite": None, "why": "model error"}
        out["tokens_in"] = tokens(SYSTEM) + tokens(p)      # estimate: local tokenizer
        out["tokens_out"] = tokens(reply)
        if reply == HANDOFF:
            return {**out, "reply": reply, "cite": None, "why": "model handed off"}
        if not cite_ok(reply, hits):
            return {**out, "reply": HANDOFF, "cite": None, "why": "bad citation"}
        cite = reply.rsplit("[", 1)[1].rstrip("]")
        if self.output_guard:
            bad = unsafe(reply, PAGE_TEXT[cite], SYSTEM, HANDOFF)
            if bad:
                return {**out, "reply": HANDOFF, "cite": None, "why": "blocked: " + bad}
        return {**out, "reply": reply, "cite": cite, "why": "answered"}


def usd_per_1000(results):
    """Model cost per 1,000 questions at MADE-UP prices, from estimated token counts."""
    n = len(results)
    tin = sum(r["tokens_in"] for r in results)
    tout = sum(r["tokens_out"] for r in results)
    return round(1000 / n * (tin * PRICE_IN + tout * PRICE_OUT) / 1e6, 4)
