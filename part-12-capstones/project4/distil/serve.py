"""The router service (Part 8 #5 FastAPI, Part 9 #20 serving): POST /route {"text": "..."} → label.
The small model answers when its top probability is at or above the threshold; otherwise the large model
answers through the real anthropic SDK (plan/fallback.yaml). In this course the SDK points at the local
stub on 127.0.0.1, so large-model replies are hand-written EXAMPLE REPLIES. Key and base URL come from
environment variables, never from code. Logs keep a hash of the text, never the text (Part 11 #7).
Rollback (episode 12): ROUTER_MODE=large_only sends every message to the large model, as before the project."""
import hashlib, json, os, socket, threading, time
import anthropic, torch, uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field
from .data import PROJECT, LABELS
from .teacher import SYSTEM, parse
from . import students

MODELS, LOG = PROJECT / "models", PROJECT / "results" / "route_log.jsonl"

def save_router(kind, model, threshold, to=MODELS, **meta):
    to.mkdir(parents=True, exist_ok=True)
    if kind == "A": torch.save(model.state_dict(), to / "router_a_head.pt")
    else: model.save_pretrained(to / "router_b")           # LoRA weights + head only
    (to / "router.json").write_text(json.dumps({"kind": kind, "threshold": threshold, "labels": LABELS, **meta}) + "\n")

def load_router(frm=MODELS):
    """(predict, threshold): predict(text) → list of 6 probabilities, from the files save_router wrote."""
    cfg = json.loads((frm / "router.json").read_text())
    if cfg["kind"] == "A":
        head = torch.nn.Linear(384, len(LABELS)); head.load_state_dict(torch.load(frm / "router_a_head.pt"))
        return (lambda t: students.probs_a(head.eval(), [t])[0]), cfg["threshold"]
    from peft import PeftModel
    m = PeftModel.from_pretrained(students.new_b().base_model.model, frm / "router_b").eval()
    return (lambda t: students.probs_b(m, [t])[0]), cfg["threshold"]

def large_client():
    url = os.environ.get("ANTHROPIC_BASE_URL", "")
    assert url.startswith("http://127.0.0.1:"), "this course only talks to the local stub"
    return anthropic.Anthropic(timeout=10, max_retries=2)  # reads ANTHROPIC_API_KEY (a placeholder) and ANTHROPIC_BASE_URL

class Message(BaseModel):
    text: str = Field(min_length=1, max_length=500)

def make_app(predict, threshold):
    app, client = FastAPI(title="Bookshop router"), large_client()
    model_id = os.environ["MODEL"]                    # pick a current model ID from the provider's models page
    mode = os.environ.get("ROUTER_MODE", "small_with_fallback")   # rollback: large_only
    assert mode in ("small_with_fallback", "large_only"), mode

    def ask_large(text):
        """Today's request (plan/system_prompt.txt). None if the call fails or the reply is not a label."""
        try:
            r = client.messages.create(model=model_id, max_tokens=20, system=SYSTEM,
                                       messages=[{"role": "user", "content": text}])
            return parse(r.content[0].text)
        except anthropic.APIError:
            return None

    @app.get("/health")
    def health():
        return {"ok": True, "threshold": threshold, "mode": mode}

    @app.post("/route")
    def route(m: Message):
        t0 = time.perf_counter()
        if mode == "large_only":                      # rollback: today's path, no small model
            p, conf, small = None, 0.0, None
        else:
            p = predict(m.text)
            conf = max(p); small = LABELS[p.index(conf)]
        label, by, large = small, "small", None
        if conf < threshold:
            large = ask_large(m.text)
            label, by = (large, "large") if large else ("other", "human")   # human queue if the large model fails
        with LOG.open("a") as f:
            f.write(json.dumps({"text_hash": hashlib.sha256(m.text.encode()).hexdigest()[:12], "small_label": small,
                                "confidence": round(conf, 3), "routed_by": by, "large_label": large}) + "\n")
        return {"label": label, "confidence": round(conf, 3), "routed_by": by,
                "ms": round((time.perf_counter() - t0) * 1000, 2)}
    return app

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

def serve(app):
    """Run uvicorn on a free 127.0.0.1 port in a thread; returns (server, base_url). Stop with server.should_exit."""
    port = free_port()
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started: time.sleep(0.05)
    return srv, f"http://127.0.0.1:{port}"
