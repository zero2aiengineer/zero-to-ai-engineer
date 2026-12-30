"""Bookshop Helper as a FastAPI service on 127.0.0.1:8968 (Production #18).

POST /digest      summarises all 20 help pages inside the request (slow).
POST /jobs        records a job and returns 202 with a job id at once.
GET  /jobs/{id}   reports status and progress; GET .../result gives the output.
"""
import threading, time
import httpx, uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import jobs
from model import summarise
from pages import all_pages

app = FastAPI()
SERVER_LOG = []


@app.post("/digest")
def digest():
    t0 = time.perf_counter()
    out = [summarise(p) for p in all_pages()]
    SERVER_LOG.append(f"digest: {len(out)} summaries in "
                      f"{time.perf_counter() - t0:.1f} s")
    return {"summaries": out}


@app.post("/jobs", status_code=202)
def create_job():
    jid = jobs.submit("digest", len(all_pages()))
    return {"job_id": jid, "status": "queued"}


@app.get("/jobs/{jid}")
def get_job(jid: str):
    s = jobs.status(jid)
    if s is None:
        raise HTTPException(404, "no such job")
    return s


@app.get("/jobs/{jid}/result")
def get_result(jid: str):
    s = jobs.status(jid)
    if s is None or s["status"] != "done":
        return JSONResponse({"detail": "not ready", **(s or {})}, status_code=409)
    return {"summaries": jobs.result(jid)}


def serve(port=8968):
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port,
                                        log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started:
        time.sleep(0.05)
    print(f"# Bookshop Helper on 127.0.0.1:{port}")
    return srv


BASE = "http://127.0.0.1:8968"
