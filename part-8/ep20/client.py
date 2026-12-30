"""Shopper side: real HTTP requests to the running helper, and a peek at
the exact request body the local stub (standing in for the provider) got."""
import json, subprocess, sys, textwrap, urllib.request
sys.path[:0] = ["shared", "../shared"]
from stores import *

URL = "http://127.0.0.1:8200"


def post(path, body):
    req = urllib.request.Request(
        URL + path, data=json.dumps(body).encode(),
        headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


def ask(cid, oid, q):
    r = post("/ask", {"customer": cid, "order": oid, "question": q})
    return r["request_id"], r["reply"]


def rate(rid, cid, rating, comment=""):
    return post("/feedback", {"request_id": rid, "customer": cid,
                              "rating": rating, "comment": comment})


def sent():
    """The raw request body the provider stand-in received last."""
    return urllib.request.urlopen("http://127.0.0.1:8201/_last").read()


def show(raw, width=46):
    body = json.loads(raw)
    print(len(raw), "bytes; user_id:", body["metadata"]["user_id"])
    for line in body["messages"][0]["content"].splitlines():
        print(textwrap.fill(line, width, subsequent_indent="  "))


def grep(word, where="data"):
    """Which files hold this text? (plain grep -rl)"""
    out = subprocess.run(["grep", "-rl", word, where],
                         capture_output=True, text=True).stdout
    print(out.strip() or "(none)")
