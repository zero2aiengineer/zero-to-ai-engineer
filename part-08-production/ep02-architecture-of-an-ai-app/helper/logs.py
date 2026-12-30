"""Logging and timing: one JSON line per step."""
import contextvars, itertools, json, time
from contextlib import contextmanager

RID = contextvars.ContextVar("rid", default="-")
SPANS = contextvars.ContextVar("spans")
_n = itertools.count(1)
_file = open("app.log", "a")


def start():
    rid = f"req_{next(_n):04d}"
    RID.set(rid)
    SPANS.set([])
    return rid


def event(layer, msg, **kw):
    line = {"rid": RID.get(), "layer": layer,
            "msg": msg, **kw}
    print(json.dumps(line), file=_file, flush=True)


@contextmanager
def span(layer, step):
    t = time.perf_counter()
    try:
        yield
    finally:
        ms = round((time.perf_counter() - t) * 1000, 2)
        SPANS.get().append((layer, step, ms))
        event(layer, step, ms=ms)
