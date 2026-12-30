"""A tiny caller for the helper's HTTP API on 127.0.0.1:8870."""
import json, urllib.request


def ask(question, upload=None, warn=False):
    data = json.dumps({"question": question, "upload": upload,
                       "warn": warn}).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8870/ask", data=data,
        headers={"content-type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["reply"]
