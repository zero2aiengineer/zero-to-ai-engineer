"""A tiny caller for the helper's HTTP API."""
import json, urllib.request, urllib.error

URL = "http://127.0.0.1:8830/ask"


def ask(message, token="demo-c002"):
    req = urllib.request.Request(
        URL, data=json.dumps({"message": message}).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())
