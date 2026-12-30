"""REPL helpers for the film (Capstone #5). Runs inside ../project2; needs the local stub (run.sh starts it)."""
import json, os, pathlib, random, sys
from collections import Counter
HERE = pathlib.Path(__file__).resolve().parent
P2 = HERE.parent / "project2"
sys.path.insert(0, str(P2)); os.chdir(P2)
from plan import TARGETS
from pipeline import read_document, parse, build_request, make_client, extract, route, backoff
import test_injection

client = make_client()                     # the real SDK, pointed at the local stub by run.sh
INV36 = "testset/inv36.pdf"
R = {r["file"]: r for r in json.load(open("results.json"))}
S = json.load(open("scores.json"))
BEFORE = HERE / "before"                   # the same batch with the catalogue check off
R0 = {r["file"]: r for r in json.load(open(BEFORE / "results.json"))}
S0 = json.load(open(BEFORE / "scores.json"))


def tests():
    names = [k for k in dir(test_injection) if k.startswith("test_")]
    for k in names:
        getattr(test_injection, k)()
    return f"{len(names)} passed"


def tries(r):
    """Each reader's try for one result: (route, problems)."""
    return [(t["route"], t["problems"]) for t in r["tries"]]
