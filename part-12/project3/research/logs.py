"""Structured logs (episode 9): one JSON object per line, one line per finished task.
Uses only the standard library's logging. Kept: ids, the stop rule, counts, tokens, made-up cost, time.
Not kept: the question, the answer, tool results (they can hold supplier or customer text); a short
hash of the question lets you match a log line to a trace without storing the text.
Nothing is written unless a handler is set up (research/ship_eval.py writes results/agent_log.jsonl)."""
import datetime, hashlib, json, logging

log = logging.getLogger("research-agent")
log.addHandler(logging.NullHandler())          # silent unless a handler is set up


class JsonLines(logging.Formatter):
    def format(self, rec):
        d = {"ts": datetime.datetime.fromtimestamp(rec.created, datetime.timezone.utc).isoformat(timespec="milliseconds"),
             "level": rec.levelname, "event": rec.getMessage()}
        d.update(getattr(rec, "fields", {}))
        return json.dumps(d, separators=(",", ":"))


def to_file(path):
    """Send this logger's records to a JSONL file (replacing old handlers)."""
    h = logging.FileHandler(path, mode="w")
    h.setFormatter(JsonLines())
    log.handlers[:] = [h]
    log.setLevel(logging.INFO)
    log.propagate = False
    return h


def task(task_id, question, stop, tools, tin, tout, usd, ms):
    log.log(logging.WARNING if stop != "final answer" else logging.INFO, "task_done", extra={"fields": {
        "task": task_id, "q_sha": hashlib.sha256(question.encode()).hexdigest()[:10], "stop": stop,
        "tool_calls": tools, "input_tokens": tin, "output_tokens": tout, "cost_usd": usd, "ms": round(ms, 1)}})
