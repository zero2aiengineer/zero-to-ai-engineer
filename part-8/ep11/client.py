"""Tiny client for the REPL demos (Production #11)."""
import json, urllib.request, urllib.error

PORTS = {"helper": 8970, "primary": 8971, "backup": 8972}


def _post(port, path, data):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}",
                                 json.dumps(data).encode(),
                                 {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def _get(port, path="/"):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}") as r:
        return json.loads(r.read())


def ask(q, path="/ask"):
    return _post(PORTS["helper"], path, {"q": q})


def outage(stub, mode):
    """Made-up outage on one local stub: 'ok', 'slow', 529, [529, 529]..."""
    _post(PORTS[stub], "/mode", {"mode": mode})


def config(**kw):
    return _post(PORTS["helper"], "/config", kw)[1]


def stats(stub=None):
    return _get(PORTS[stub])["calls"] if stub else _get(PORTS["helper"])
