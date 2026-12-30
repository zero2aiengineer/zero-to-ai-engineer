"""FastAPI service (Part 8): POST /ask {"question": "..."} → reply, cite, why, ms. GET /health.
Run on 127.0.0.1 only; serve() picks a free port and returns the uvicorn server so it can be stopped.
Episode 3: one structured (JSON) log line per request; personal data is redacted before it is written."""
import json, logging, socket, threading, time, uuid
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field
from .guard import MAX_CHARS, redact

log = logging.getLogger("support")


class Redact(logging.Filter):
    """Last line of defence: redact every log message, even if a caller forgot."""
    def filter(self, record):
        record.msg = redact(str(record.msg))
        return True


def setup_logging(path=None):
    h = logging.FileHandler(path) if path else logging.StreamHandler()
    h.addFilter(Redact())
    log.handlers[:] = [h]
    log.setLevel(logging.INFO)
    log.propagate = False


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_CHARS)


def make_app(assistant):
    app = FastAPI(title="Bookshop help assistant")

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.post("/ask")
    def ask(body: Question):
        t0 = time.perf_counter()
        a = assistant.ask(body.question)
        out = {"reply": a["reply"], "cite": a["cite"], "why": a["why"],
               "tokens_in": a["tokens_in"], "tokens_out": a["tokens_out"],
               "ms": round((time.perf_counter() - t0) * 1000, 1)}
        log.info(json.dumps({"id": uuid.uuid4().hex[:8], "route": "/ask", "question": a["question"],
                             **{k: out[k] for k in ("why", "cite", "tokens_in", "tokens_out", "ms")}}))
        return out
    return app


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve(app):
    port = free_port()
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started:
        time.sleep(0.05)
    return srv, f"http://127.0.0.1:{port}"
