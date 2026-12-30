"""One streamed request through the service: print each SSE event's name and
when it arrived. Timings: local, one machine; stub delays are made up."""
import json, time
import httpx
URL = "http://127.0.0.1:18813/ask"
Q = {"q": "Where is BK-1003? Can I return physical books after delivery?", "order": "BK-1003"}
t0 = time.perf_counter(); name = None
with httpx.stream("GET", URL, params=Q, timeout=30) as r:
    for line in r.iter_lines():
        if line.startswith("event: "):
            name = line[7:]
        elif line.startswith("data: "):
            d = json.loads(line[6:]); t = time.perf_counter() - t0
            extra = repr(d["delta"]["text"]) if name == "content_block_delta" else ""
            print(f"{t:6.3f} s  {name} {extra}")
