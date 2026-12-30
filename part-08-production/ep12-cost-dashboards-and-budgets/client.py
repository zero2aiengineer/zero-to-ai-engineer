"""Tiny client for the local Bookshop Helper on 127.0.0.1:8972."""
import json, urllib.request
URL = "http://127.0.0.1:8972"


def ask(customer, feature, question):
    req = urllib.request.Request(URL, json.dumps(
        {"customer": customer, "feature": feature, "question": question}).encode(),
        {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def get(path):
    return urllib.request.urlopen(URL + path).read().decode()
