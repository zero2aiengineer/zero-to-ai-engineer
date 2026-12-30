"""python -m distil.evaluate (episode 12): evaluate the served router on a NEW held-out set, make one honest
attempt to cut the fallback rate, check drift, cost and latency, and write the evidence the release gate reads.
All data made up. The large model is a local stub with hand-written example replies (never a real model).
Timings are local, one machine. Order matters: the new set is scored with episode 11's router unchanged first."""
import collections, contextlib, json, os, shutil, statistics, time
from scipy.stats import chi2_contingency, ks_2samp
from .data import PROJECT, LABELS, SETS
from .plan import load
from . import cost, fresh, stub, teacher, students as st
from .serve import LOG, MODELS, load_router, make_app, save_router, serve
from .build import client, p95

RESULTS = PROJECT / "results"
V1, V2 = MODELS / "v1", MODELS / "v2"
TOK = json.loads((RESULTS / "baseline.json").read_text())["tokens_estimate"]

@contextlib.contextmanager
def running(folder=MODELS, mode=None):
    """Start the stub and the router from `folder` on free 127.0.0.1 ports; always stop both."""
    s_srv, s_url = stub.start()
    os.environ["ANTHROPIC_BASE_URL"] = s_url
    if mode: os.environ["ROUTER_MODE"] = mode
    api, url = serve(make_app(*load_router(folder)))
    try:
        yield client(url)
    finally:
        api.should_exit = True; s_srv.shutdown(); s_srv.server_close()
        os.environ.pop("ROUTER_MODE", None); time.sleep(0.3)

def score(post, rows):
    """Every message through /route: right answers, who answered, invalid labels, misses, by style."""
    got = [post(r["text"])[1] for r in rows]
    ok = [g["label"] == r["label"] for g, r in zip(got, rows)]
    by = collections.Counter(g["routed_by"] for g in got)
    out = {"right": sum(ok), "n": len(rows), "small": by["small"], "large": by["large"], "human": by["human"],
           "fallback": round((by["large"] + by["human"]) / len(rows), 3),
           "invalid": sum(g["label"] not in LABELS for g in got),
           "small_right": sum(k for k, g in zip(ok, got) if g["routed_by"] == "small"),
           "conf": [g["confidence"] for g in got], "labels": [g["label"] for g in got]}
    if "style" in rows[0]:
        out["by_style"] = {s: f"{sum(k for k, r in zip(ok, rows) if r['style'] == s)}/"
                              f"{sum(r['style'] == s for r in rows)}" for s in dict.fromkeys(r["style"] for r in rows)}
    return out

def show(name, s):
    print(f"{name:<6} right {s['right']}/{s['n']}  small {s['small']}  large {s['large']}  human {s['human']}"
          f"  fallback {s['fallback']:.0%}")

def large_only(rows, base_url):
    """Today's system: the large model (stub, example replies) on every message."""
    rs = [teacher.route(r["text"], base_url) for r in rows]
    return {"right": sum(x["label"] == r["label"] for x, r in zip(rs, rows)), "n": len(rows),
            "invalid": sum(x["label"] is None for x in rs)}

# ---- one attempt: add hard-style teacher labels to training ---------------------------------------------
def slice_labels():
    """The teacher's (stub's) labels for the 36 hard-style training messages, collected like episode 10's."""
    s_srv, s_url = stub.start()
    try:
        return [{"text": r["text"], "teacher": teacher.route(r["text"], s_url)["label"], "shop": r["label"]}
                for r in fresh.SLICE]
    finally:
        s_srv.shutdown(); s_srv.server_close()

def retrain(extra):
    """A again, on 132 old + the new teacher labels (invalid dropped). Threshold re-picked on 5 template folds
    of this training set only, with the same rule and cap as episode 11. Never looks at test, hard or new."""
    X, Y, G = st.training_set("teacher")
    keep = [r for r in extra if r["teacher"] in LABELS]
    X2 = X + [r["text"] for r in keep]; Y2 = Y + [LABELS.index(r["teacher"]) for r in keep]
    G2 = G + [st.template(t) for t in X2[len(X):]]
    head = st.train_a(X2, Y2)[0]
    P = st.oof("A", X2, Y2, G2)
    pick, met = st.pick_threshold(P, Y2, cap=load("metrics.yaml")["fallback_rate"]["max"])
    return head, pick, met, {"n": len(X2), "oof_agree": st.score(P, Y2), "P": P, "Y": Y2}

# ---- drift: training vs the new set ------------------------------------------------------------------------
def drift(train_labels, train_conf, new_labels, new_conf, threshold, rule=None):
    """Label mix (chi-square, as Production #22) and confidence (share below threshold, median, KS test).
    New-set labels are the router's own answers: live traffic has no gold labels."""
    rule = rule or load("drift.yaml")
    table = [[train_labels.count(l) for l in LABELS], [new_labels.count(l) for l in LABELS]]
    r = chi2_contingency(table)
    low = lambda c: round(sum(x < threshold for x in c) / len(c), 3)
    ks = ks_2samp(train_conf, new_conf)
    out = {"table": table, "chi2": round(float(r.statistic), 1), "dof": int(r.dof), "p": float(f"{r.pvalue:.2g}"),
           "cells_expected_under_5": int((r.expected_freq < 5).sum()),     # scipy: then p is only rough
           "low_train": low(train_conf), "low_new": low(new_conf),
           "median_train": round(statistics.median(train_conf), 3), "median_new": round(statistics.median(new_conf), 3),
           "ks_p": float(f"{ks.pvalue:.2g}")}
    out["alerts"] = [k for k, hit in (("label mix", out["p"] < rule["label_mix_p_below"]),
                                      ("low confidence", out["low_new"] > rule["low_confidence_share_above"])) if hit]
    return out

def oof_v1():
    """Episode 11's out-of-fold probabilities and teacher labels (training set, 132)."""
    o = json.loads((RESULTS / "oof.json").read_text())["A"]; return o["p"], o["y"]

def drift_of(e, P, Y):
    """Drift for one evaluated version: its training (P, Y out-of-fold) vs its answers on the new set."""
    return drift([LABELS[y] for y in Y], [max(p) for p in P], e["new"]["labels"], e["new"]["conf"], e["threshold"])

# ---- latency: both paths -----------------------------------------------------------------------------------
def latency(post, texts, passes=5, warm=20):
    """Each message `passes` times, one at a time over one HTTP connection, after `warm` warm-up calls."""
    for t in texts[:warm]: post(t)
    ms = {"small": [], "fallback": []}
    for _ in range(passes):
        for t in texts:
            t0 = time.perf_counter(); _, g = post(t); d = (time.perf_counter() - t0) * 1000
            ms["small" if g["routed_by"] == "small" else "fallback"].append(d)
    return {k: {"n": len(v), "p50": round(statistics.median(v), 2), "p95": round(p95(v), 2)} for k, v in ms.items()}

def bill(fallback):
    t = cost.today(TOK["in_mean"], TOK["out_mean"]); p = cost.planned(TOK["in_mean"], TOK["out_mean"], fallback)
    return {"large_only": round(t, 2), "small_fallback": round(p, 2), "share": round(p / t, 3), "fallback": fallback}

def evaluate(folder, name):
    """Everything the gate needs for one router version, from one run of the service."""
    with running(folder) as post:
        out = {"version": name, "threshold": json.loads((folder / "router.json").read_text())["threshold"],
               **{s: score(post, rows) for s, rows in (("test", SETS["test"]), ("hard", SETS["hard"]),
                                                       ("new", fresh.NEW))}}
        texts = [r["text"] for r in SETS["test"] + SETS["hard"] + fresh.NEW]
        out["latency_ms"] = latency(post, texts)
    out["cost"] = bill(out["new"]["fallback"])
    return out

def slim(e):
    return {k: ({kk: vv for kk, vv in v.items() if kk not in ("conf", "labels")} if isinstance(v, dict) else v)
            for k, v in e.items()}

def main():
    print("== new held-out set (written for episode 12; never trained or tuned on)")
    print(fresh.build_replies()); chk = fresh.check_new(); print(chk)
    if "trained_on" not in json.loads((MODELS / "router.json").read_text()):   # episode 11's build output
        V1.mkdir(parents=True, exist_ok=True)                                  # kept as v1 for comparison
        for f in ("router.json", "router_a_head.pt"): shutil.copy(MODELS / f, V1 / f)
    s_srv, s_url = stub.start()
    try:
        large = {s: large_only(rows, s_url) for s, rows in (("test", SETS["test"]), ("hard", SETS["hard"]),
                                                            ("new", fresh.NEW))}
    finally:
        s_srv.shutdown(); s_srv.server_close()
    print("large only (stub):", {k: f"{v['right']}/{v['n']}" for k, v in large.items()})

    LOG.unlink(missing_ok=True)
    e1 = evaluate(V1, "v1"); print("== v1 (episode 11 router, unchanged)")
    for s in ("test", "hard", "new"): show(s, e1[s])
    print("new by style:", e1["new"]["by_style"])

    print("== one attempt: + 36 hard-style teacher labels, threshold re-picked on folds")
    extra = slice_labels()
    print("slice labels", len(extra), "invalid", sum(r["teacher"] not in LABELS for r in extra),
          "disagree with shop", sum(r["teacher"] != r["shop"] for r in extra))
    head, pick, met, info = retrain(extra)
    print(f"training {info['n']}  out-of-fold agree {info['oof_agree']}/{info['n']}  threshold {pick['th']}"
          f"  fallback on folds {pick['fallback']}/{info['n']}  0.95 met {met}")
    save_router("A", head, pick["th"], to=V2, trained_on=info["n"])
    e2 = evaluate(V2, "v2"); print("== v2 (candidate)")
    for s in ("test", "hard", "new"): show(s, e2[s])
    print("new by style:", e2["new"]["by_style"])

    print("== drift: training (out-of-fold) vs new set")
    d = {"v1": drift_of(e1, *oof_v1()), "v2": drift_of(e2, info["P"], info["Y"])}
    for k, v in d.items(): print(k, v)

    print("== rollback drill: ROUTER_MODE=large_only")
    with running(V2, mode="large_only") as post:
        rb = score(post, fresh.NEW)
    show("new", rb)

    print("== the six risks from plan/risks.yaml")
    from . import risks
    rk = risks.run(extra, d["v2"]["alerts"], V2)

    out = {"note": "Made-up data. Large model = local stub with hand-written example replies. Timings local, one machine.",
           "new_set": chk, "large_only": large, "v1": slim(e1), "v2": slim(e2),
           "attempt": {"slice": len(extra), "invalid": sum(r["teacher"] not in LABELS for r in extra),
                       "disagree": sum(r["teacher"] != r["shop"] for r in extra), "training": info["n"],
                       "oof_agree": info["oof_agree"], "threshold": pick, "met_0.95": met},
           "drift": d, "rollback_drill": slim({"new": rb})["new"], "risks": rk}
    (RESULTS / "eval.json").write_text(json.dumps(out, indent=1) + "\n")
    print("servers stopped; wrote results/eval.json  (next: python -m distil.gate)")

if __name__ == "__main__":
    main()
