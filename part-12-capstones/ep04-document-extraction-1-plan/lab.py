"""REPL helpers for the film (Capstone #4). Runs inside ../project2."""
import json, os, pathlib, sys
from collections import Counter
P2 = pathlib.Path(__file__).resolve().parent.parent / "project2" if (pathlib.Path(__file__).resolve().parent.parent / "project2").exists() else pathlib.Path(__file__).resolve().parent / "project2"
sys.path.insert(0, str(P2)); os.chdir(P2)
from pydantic import ValidationError
from schema import Invoice, problems, FIELDS
from plan import *
from baseline import read_text, parse
from verify_testset import verify

truth = json.load(open("testset/truth.json"))


def errors(d):
    try:
        Invoice.model_validate(d)
        return []
    except ValidationError as e:
        return [(".".join(map(str, x["loc"])), x["type"]) for x in e.errors()]
