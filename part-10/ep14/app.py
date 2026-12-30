"""A small upload endpoint for the receipt scanner (See and Hear #14). Runs on 127.0.0.1 only."""
import json, os, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi import FastAPI, UploadFile, HTTPException
from scanner import scan

app = FastAPI()
QUEUE = "review_queue.jsonl"
os.makedirs("uploads", exist_ok=True)


@app.post("/receipts")
async def receipts(file: UploadFile):
    if file.content_type not in ("image/png", "image/jpeg"):
        raise HTTPException(415, "send a PNG or JPEG")
    t0 = time.perf_counter()
    data = await file.read()
    path = f"uploads/{uuid.uuid4().hex[:8]}" + (".jpg" if file.content_type == "image/jpeg" else ".png")
    open(path, "wb").write(data)
    out = scan(path)
    out["file"] = file.filename
    if out["status"] == "review":                      # a person looks at these
        with open(QUEUE, "a") as q:
            q.write(json.dumps({"file": file.filename, "problems": out["tries"][-1]["problems"]}) + "\n")
    out["server_ms"] = round((time.perf_counter() - t0) * 1000)
    return out


@app.get("/review")
def review():
    if not os.path.exists(QUEUE): return []
    return [json.loads(l) for l in open(QUEUE)]
