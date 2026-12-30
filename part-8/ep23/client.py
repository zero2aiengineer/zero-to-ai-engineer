"""Tiny HTTP helpers for the replay (stdlib only)."""
import json, urllib.request, urllib.error

BASE = "http://127.0.0.1:8923"


def ask(q):
    req = urllib.request.Request(BASE + "/ask", json.dumps({"q": q}).encode(),
                                 {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def get(path):
    try:
        r = urllib.request.urlopen(BASE + path)
        return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
