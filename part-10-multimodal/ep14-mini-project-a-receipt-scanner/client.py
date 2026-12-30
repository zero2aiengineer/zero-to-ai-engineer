"""Upload every receipt to the local endpoint and time each request (local, one machine)."""
import json, os, statistics, sys, time
import httpx

URL = f"http://127.0.0.1:{os.environ['APP_PORT']}"
truth = json.load(open("truth.json"))
with httpx.Client(timeout=60) as c:
    c.post(URL + "/receipts", files={"file": ("warm-up.png", open("receipts/r01.png", "rb"), "image/png")})
    results = []
    for path in truth:
        mt = "image/jpeg" if path.endswith(".jpg") else "image/png"
        t0 = time.perf_counter()
        r = c.post(URL + "/receipts", files={"file": (path, open(path, "rb"), mt)})
        ms = (time.perf_counter() - t0) * 1000
        out = r.json(); out["client_ms"] = round(ms)
        results.append(out)
        print(path, r.status_code, out["route"], out["status"], out["client_ms"], "ms")
    bad = c.post(URL + "/receipts", files={"file": ("notes.txt", b"hello", "text/plain")})
    print("text upload:", bad.status_code, bad.json())
    print("review queue:", c.get(URL + "/review").json())
json.dump(results, open("results.json", "w"), indent=1)
