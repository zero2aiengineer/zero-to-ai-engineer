"""Latency over real HTTP on one machine: 89 messages x 5 passes, one at a time, after 20 warm-up calls."""
import http.client, json, sys, time, statistics, pathlib
HERE = pathlib.Path(__file__).parent
port = int(sys.argv[1]); P = json.load(open(HERE / "probs.json")); X = P["test_text"] + P["hard_text"]
c = http.client.HTTPConnection("127.0.0.1", port)
def call(t):
    c.request("POST", "/route", json.dumps({"text": t}), {"Content-Type": "application/json"})
    r = c.getresponse(); return r.status, json.loads(r.read())
for t in X[:20]: call(t)
total, model = [], []
for _ in range(5):
    for t in X:
        t0 = time.perf_counter(); s, b = call(t); total.append((time.perf_counter() - t0) * 1000); model.append(b["model_ms"])
q = lambda v, p: statistics.quantiles(v, n=100)[p - 1]
print(f"requests {len(total)}  round trip ms  p50 {statistics.median(total):.2f}  p95 {q(total, 95):.2f}  max {max(total):.2f}")
print(f"inside the handler ms  p50 {statistics.median(model):.2f}  p95 {q(model, 95):.2f}")
