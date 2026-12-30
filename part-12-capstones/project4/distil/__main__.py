"""./run.sh: build the example replies, check the plan, measure the baseline, write results/."""
import json
from . import *
from .stub import start

print("== data"); print(data_summary())
print("== example replies (hand-written stand-in for the large model)"); print(replies.build())
print("== targets"); targets()
print("== fallback problems", check_fallback())
print("== risks"); linked()
print("== candidates"); candidates()
srv, base = start()
try:
    print("== baseline (local stub, example replies)")
    res = run_all(base)
    acc = accuracy(res)
    for s in res: print(s, "wrong:", wrong(res, s))
    noise = teacher_vs_labels(res); print("label noise in train:", noise)
    tok = tokens(res)
    bill(tok["in_mean"], tok["out_mean"])
    s = save(res, acc, tok, noise)
    print("stub round trip p95 ms (local stub, not a model):", s["stub_round_trip_ms_p95_local"])
finally:
    srv.shutdown(); srv.server_close()
print("Next: build it")
