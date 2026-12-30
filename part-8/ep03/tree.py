"""Read the span files of both services and print each trace as a tree:
indent = child of the line above, time in ms, which service."""
import json, sys
from datetime import datetime


def load(paths):
    spans = []
    for p in paths:
        spans += [json.loads(line) for line in open(p)]
    return spans


def ms(s):
    t = lambda k: datetime.fromisoformat(s[k].replace("Z", "+00:00"))
    return round((t("end_time") - t("start_time")).total_seconds() * 1000)


def show(spans, last=False):
    kids = {}
    for s in spans:
        kids.setdefault(s["parent_id"], []).append(s)

    def walk(s, d):
        svc = s["resource"]["attributes"]["service.name"]
        print(f'{"  " * d}{s["name"]:<{18 - 2 * d}} {ms(s):>5} ms  {svc}')
        for c in sorted(kids.get(s["context"]["span_id"], []),
                        key=lambda c: c["start_time"]):
            walk(c, d + 1)
    roots = sorted(kids[None], key=lambda r: r["start_time"])
    for root in roots[-1:] if last else roots:
        print("trace", root["context"]["trace_id"][2:])
        walk(root, 0)


if __name__ == "__main__":
    args = sys.argv[1:]
    last = "--last" in args
    show(load([a for a in args if a != "--last"]), last)
