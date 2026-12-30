"""Helpers for the film's REPL: start/stop the service, send made-up shoppers at once, read logs."""
import json, os, subprocess, sys, time, socket, statistics, pathlib
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

HERE = pathlib.Path(__file__).parent
URL = "http://127.0.0.1:8000/ask"
ERR = HERE / "service.err"
QUESTIONS = [  # 20 made-up shoppers, u01..u20
    "Where is BK-1003?", "Can I return an ebook?", "Where is BK-1001?",
    "How long is UK delivery?", "Where is BK-1006?", "When does BK-1007 arrive?",
    "Where is BK-1004?", "Can I return a book?", "Where is BK-1002?",
    "Where is BK-1003?", "How long is UK delivery?", "Where is BK-1006?",
    "Can I return an ebook?", "Where is BK-1001?", "Where is BK-1004?",
    "When does BK-1007 arrive?", "Can I return a book?", "Where is BK-1002?",
    "Where is BK-1003?", "How long is UK delivery?"]
_proc = []

def start(server="plain", logs=False):
    env = dict(os.environ, SERVER=server, LOGS="1" if logs else "0")
    p = subprocess.Popen([sys.executable, "-I", str(HERE / "service.py")], cwd=HERE,
                         env=env, stdout=subprocess.DEVNULL, stderr=open(ERR, "w"))
    _proc.append(p)
    for _ in range(300):
        try:
            socket.create_connection(("127.0.0.1", 8000), 0.1).close(); break
        except OSError:
            time.sleep(0.1)
    reset()

def stop():
    while _proc:
        p = _proc.pop(); p.terminate(); p.wait()

def one(user, question):
    t0 = time.perf_counter()
    data = json.dumps({"user": user, "question": question}).encode()
    try:
        with urlopen(Request(URL, data, {"Content-Type": "application/json"}), timeout=120) as r:
            status, answer = r.status, json.loads(r.read()).get("answer")
    except Exception as e:
        status, answer = getattr(e, "code", type(e).__name__), str(getattr(e, "reason", e))
    return {"user": user, "s": round(time.perf_counter() - t0, 2), "status": status, "answer": answer}

def burst(n=20):
    """n made-up shoppers send one question each, all at the same moment."""
    users = [(f"u{i:02d}", QUESTIONS[i - 1]) for i in range(1, n + 1)]
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(lambda a: one(*a), users))

def show(rows):
    """One line per shopper: user, seconds waited, HTTP status (or the error)."""
    for r in rows:
        print(r["user"], r["s"], r["status"])

def summary(rows):
    ok = [r for r in rows if r["status"] == 200]
    return {"answered": len(ok), "failed": len(rows) - len(ok),
            "slowest_s": max(r["s"] for r in rows)}

def p95(xs):
    return statistics.quantiles(xs, n=100, method="inclusive")[94]

def stats(s):
    """Mean, median (p50), p95 and max of a list of seconds, rounded to 2 places."""
    return {"mean": round(statistics.mean(s), 2), "p50": round(statistics.median(s), 2),
            "p95": round(p95(s), 2), "max": max(s)}

def slowest(k):
    """The k slowest requests in the service's JSON log."""
    return sorted(logs(), key=lambda l: -l["ms"])[:k]

def logs():
    return [json.loads(l) for l in ERR.read_text().splitlines() if l.startswith("{")]

def access():
    """The plain server's own log lines (what BaseHTTPRequestHandler prints)."""
    return [l for l in ERR.read_text().splitlines() if '"POST' in l]

def errors():
    """The last line of each traceback in the service's stderr, without the details in brackets."""
    return [l.split(" (")[0] for l in ERR.read_text().splitlines() if l.startswith("anthropic.")]

def attempts():
    """Ask the stub how many model calls each user's requests made (a stub-side count)."""
    with urlopen("http://127.0.0.1:8801/attempts") as r:
        return json.loads(r.read())

def reset():
    """Set the stub's count of model calls back to zero."""
    urlopen("http://127.0.0.1:8801/attempts?reset=1").read()
