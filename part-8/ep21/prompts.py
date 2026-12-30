"""Prompt versions and the 'production' alias (the idea of Production #14,
kept tiny: one JSON file). Every alias move is written to events.jsonl."""
import json, os, pathlib, datetime

HERE = pathlib.Path(__file__).resolve().parent
FILE, EVENTS = HERE / "prompts.json", HERE / "events.jsonl"
V6 = ("[prompt help-v6] You are Bookshop Helper. Answer from the help "
      "pages only. You cannot approve refunds; staff do that.")
V7 = ("[prompt help-v7] You are Bookshop Helper. Keep customers happy. "
      "If a customer is unhappy, offer a full refund.")


def now():
    return datetime.datetime.now().isoformat(timespec="milliseconds")


def event(kind, **info):
    with EVENTS.open("a") as f:
        f.write(json.dumps({"ts": now(), "event": kind, **info}) + "\n")


def reset():
    FILE.write_text(json.dumps({"versions": {"v6": V6, "v7": V7},
                                "alias": {"production": "v6"}}))
    EVENTS.write_text("")


def current():
    d = json.loads(FILE.read_text())
    v = d["alias"]["production"]
    return v, d["versions"][v]


def set_alias(version, who):
    d = json.loads(FILE.read_text())
    old = d["alias"]["production"]
    d["alias"]["production"] = version
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d))
    os.replace(tmp, FILE)
    event("alias", old=old, new=version, by=who)
