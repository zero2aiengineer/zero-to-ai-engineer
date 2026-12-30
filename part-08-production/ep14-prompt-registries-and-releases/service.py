"""Bookshop Helper as a FastAPI service on 127.0.0.1:8964 (Production #14).

/ask/file reads the prompt from prompt.txt (edited in place, no record).
/ask reads the prompt from the registry by alias, on every request, and logs
which version answered. The model is a local stub (example replies).
"""
import json, logging, pathlib, threading, time
import httpx, uvicorn
from fastapi import FastAPI
from bot import answer
from registry import Registry

HERE = pathlib.Path(__file__).resolve().parent
log = logging.getLogger("helper")
log.addHandler(logging.FileHandler(HERE / "helper.log"))
log.setLevel(logging.INFO)
app = FastAPI()
rid = 0


def next_rid():
    global rid
    rid += 1
    return rid


@app.post("/ask/file")
def ask_file(body: dict):
    system = (HERE / "prompt.txt").read_text()
    text = answer(system, body["q"])
    log.info(json.dumps({"rid": next_rid(), "q": body["q"]}))
    return {"answer": text}


@app.post("/ask")
def ask(body: dict):
    reg = Registry(HERE / "prompts.db")
    v, system = reg.get("helper", "production")
    text = answer(system, body["q"])
    rec = {"rid": next_rid(), "prompt": "helper",
           "version": v}
    log.info(json.dumps(rec))
    return {"answer": text, "prompt_version": v}


def serve(port=8964):
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port,
                                        log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started:
        time.sleep(0.05)
    print(f"# Bookshop Helper on 127.0.0.1:{port}")
    return srv


def ask_via(path, q, port=8964):
    return httpx.post(f"http://127.0.0.1:{port}{path}", json={"q": q}).json()


def ask_v(q, port=8964):
    r = ask_via("/ask", q, port)
    return r["answer"], r["prompt_version"]


def last_log():
    print((HERE / "helper.log").read_text().splitlines()[-1])
