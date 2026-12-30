"""Shopper side for the film: real HTTP requests to the running helper."""
import json, os, re, urllib.error, urllib.request
URL = f"http://127.0.0.1:{os.environ['HELPER_PORT']}"
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "helper.log")


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(URL + path, data=data, method=method,
                                 headers={"content-type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as e:
        r = e
    out = json.loads(r.read())
    out.pop("request_id", None)          # the id is in the header too
    print(r.status, "x-request-id:", r.headers.get("x-request-id"))
    for k, v in out.items():
        print(f"  {k}: {v}")


def get(path):
    call("GET", path)


def ask(q, who="C001"):
    call("POST", "/ask", {"customer": who, "question": q})


def log_with(pattern):
    """Log lines that match a regex: question field only."""
    for line in open(LOG):
        if re.search(pattern, line):
            print(json.loads(line)["question"])
