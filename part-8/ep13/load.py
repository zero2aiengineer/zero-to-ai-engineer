"""Send N requests one at a time to the service and time each one:
first word (first text_delta, or the whole JSON body when not streaming)
and total. Writes results to <name>.json. Timings: local, one machine."""
import json, sys, time
import httpx

N, NAME = int(sys.argv[1]), sys.argv[2]
URL = "http://127.0.0.1:18813/ask"
Q = {"q": "Where is BK-1003? Can I return physical books after delivery?",
     "order": "BK-1003"}
rows, bad = [], 0
with httpx.Client(timeout=30) as c:
    for i in range(N):
        t0 = time.perf_counter(); first = None
        seen = ""
        with c.stream("GET", URL, params=Q) as r:
            for line in r.iter_lines():
                seen += line
                if first is None and ('"text_delta"' in line or '"reply"' in line):
                    first = time.perf_counter() - t0
        total = time.perf_counter() - t0
        bad += r.status_code != 200 or "BK-1003" not in seen
        rows.append({"first": round(first, 4), "total": round(total, 4)})
json.dump(rows, open(f"{NAME}.json", "w"))
print(NAME, "done", len(rows), "bad", bad)
