"""A small trace viewer: read the OpenTelemetry spans (one JSON object per line) and print one task's
trace as a tree (indent = child of the line above; times in ms, local, one machine).
python -m research.view results/agent_traces.jsonl t01"""
import json, sys
from datetime import datetime


def load(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def ms(s):
    t = lambda k: datetime.fromisoformat(s[k].replace("Z", "+00:00"))
    return (t("end_time") - t("start_time")).total_seconds() * 1000


def label(s):
    a = s["attributes"]
    n = s["name"]
    if n == "task": return f"task {a['task']} ({a.get('stop', '')})"
    if n == "model_call": return f"model_call {a['step']} in {a['input_tokens']} out {a['output_tokens']}"
    if n == "tool_call": return f"tool {a['tool']} {'ok' if a.get('ok') else 'ERROR'}"
    if n == "confirm": return f"confirm {a['tool']}: {a['answer']}"
    if n == "blocked": return f"blocked {a['tool']}: {a['why']}"
    return n


def show(spans, task):
    spans = [s for s in spans if s["attributes"].get("task") == task]
    kids = {}
    for s in spans:
        kids.setdefault(s["parent_id"], []).append(s)
    def walk(s, d):
        print(f"{'  ' * d}{label(s):<{44 - 2 * d}}{ms(s):5.1f} ms")
        for c in sorted(kids.get(s["context"]["span_id"], []), key=lambda c: c["start_time"]):
            walk(c, d + 1)
    for root in kids.get(None, []):
        a = root["attributes"]
        walk(root, 0)
        print(f"in {a['input_tokens']} out {a['output_tokens']} tokens, USD {a['cost_usd']} (made-up)")


if __name__ == "__main__":
    show(load(sys.argv[1]), sys.argv[2])
