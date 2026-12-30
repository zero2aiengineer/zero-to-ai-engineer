"""Tiny client for the local Bookshop Helper on 127.0.0.1:8964."""
import json, urllib.request
URL = "http://127.0.0.1:8964"


def post(path, **body):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(),
                                 {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def ask(customer, q, exp="help-ab", day=1):
    return post("/ask", exp=exp, day=day, customer=customer, q=q)
