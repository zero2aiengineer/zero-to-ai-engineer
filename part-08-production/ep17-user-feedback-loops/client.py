"""Tiny client for the helper on 127.0.0.1:8978 (stdlib only)."""
import json, urllib.request, urllib.error

BASE = "http://127.0.0.1:8978"


def post(path, **body):
    req = urllib.request.Request(BASE + path,
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def ask(session, question, **more):
    """POST /ask and return the JSON body."""
    return post("/ask", session=session, question=question, **more)[1]
