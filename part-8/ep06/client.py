"""Tiny client for the REPL: ask() posts to the local service."""
import json, urllib.request, urllib.error

def ask(message, token="demo-c002", path="/ask"):
    req = urllib.request.Request("http://127.0.0.1:8966" + path,
        data=json.dumps({"message": message}).encode(),
        headers={"Authorization": "Bearer " + token,
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())

def calls():
    with urllib.request.urlopen("http://127.0.0.1:8966/") as r:
        return json.loads(r.read())["model"]

def stub_saw():
    with urllib.request.urlopen("http://127.0.0.1:8967/last") as r:
        return json.loads(r.read())["user"]
