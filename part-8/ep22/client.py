"""Tiny client for the helper on 127.0.0.1:8962 (stdlib only)."""
import json, urllib.request

BASE = "http://127.0.0.1:8962"


def ask(question):
    req = urllib.request.Request(BASE + "/ask",
        data=json.dumps({"question": question}).encode(),
        headers={"content-type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())
