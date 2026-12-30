"""python -m distil.build (episode 11): train both students on the teacher's labels, choose one and its
threshold on out-of-fold training predictions, score test and hard once, serve it on 127.0.0.1 with the
large-model fallback (anthropic SDK → local stub), measure latency, write results/build.json, stop servers.
All data made up; large-model replies are hand-written example replies; timings are local, one machine."""
import http.client, json, os, statistics, time
from .data import PROJECT, LABELS, SETS
from .plan import load
from . import students as st, stub
from .serve import LOG, load_router, make_app, save_router, serve

EXAMPLES = ["Is BK-1007 on its way?", "Please stop the marketing newsletters"]

def p95(v): return statistics.quantiles(v, n=100)[94]

def held(kind, model):
    """Right answers on test (47) and hard (42), against the shop's labels."""
    return {s: st.score(v["p"], v["y"]) for s, v in st.held_out(kind, model).items()}

def compare(a, b, a_shop):
    """The large model (episode 10's baseline) and the students, on the same sets."""
    base = json.loads((PROJECT / "results" / "baseline.json").read_text())["accuracy"]
    rows = {"large (stub)": {s: base[s]["right"] for s in ("test", "hard")},
            "A teacher": held("A", a), "B teacher": held("B", b), "A shop": held("A", a_shop)}
    print(f"{'model':<14}{'test':>7}{'hard':>7}")
    for k, v in rows.items(): print(f"{k:<14}{v['test']:>4}/47{v['hard']:>4}/42")
    return rows

def client(url):
    """post(text) → (status, body) over one HTTP connection to the router."""
    c = http.client.HTTPConnection("127.0.0.1", int(url.rsplit(":", 1)[1]))
    def post(text):
        c.request("POST", "/route", json.dumps({"text": text}), {"content-type": "application/json"})
        r = c.getresponse(); return r.status, json.loads(r.read())
    return post

def system(post):
    """Every test and hard message through the service: right answers and who answered."""
    out = {}
    for s in ("test", "hard"):
        got = [post(r["text"])[1] for r in SETS[s]]
        right = sum(g["label"] == r["label"] for g, r in zip(got, SETS[s]))
        by = {k: sum(g["routed_by"] == k for g in got) for k in ("small", "large", "human")}
        out[s] = {"right": right, "n": len(got), **by}
        print(f"{s:<5} right {right}/{len(got)}  small {by['small']}  large {by['large']}  human {by['human']}")
    return out

def latency(post, passes=5):
    """89 messages x 5 passes, one at a time, after 20 warm-up calls; round trip, split by path."""
    X = [r["text"] for s in ("test", "hard") for r in SETS[s]]
    for t in X[:20]: post(t)
    ms = {"small": [], "large": []}
    for _ in range(passes):
        for t in X:
            t0 = time.perf_counter(); _, g = post(t); d = (time.perf_counter() - t0) * 1000
            ms["small" if g["routed_by"] == "small" else "large"].append(d)
    out = {k: {"n": len(v), "p50": round(statistics.median(v), 2), "p95": round(p95(v), 2)} for k, v in ms.items()}
    for k, v in out.items(): print(f"{k:<6} n {v['n']:>3}  p50 {v['p50']:6.2f} ms  p95 {v['p95']:6.2f} ms")
    return out

def main():
    out = {"note": "Made-up data. Large model = local stub with hand-written example replies. Timings local, one machine."}
    X, Y, G = st.training_set("teacher"); _, Ys, _ = st.training_set("shop")
    print("== training set (teacher labels)")
    print(f"labels 133  invalid dropped {133 - len(X)}  kept {len(X)}  disagree with shop {sum(a != b for a, b in zip(Y, Ys))}")

    print("== train on all teacher labels")
    t0 = time.perf_counter(); st.embed(X); emb_s = time.perf_counter() - t0
    a, la, sa = st.train_a(X, Y)
    b, lb, sb = st.train_b(X, Y)
    print(f"A trainable {st.trainable(a):,}  loss step 1 {la[0]:.3f} → step 300 {la[-1]:.3f}  {sa:.2f} s (+ {emb_s:.2f} s to embed)")
    print(f"B trainable {st.trainable(b):,}  loss epoch 1 {lb[0]:.3f} → epoch 20 {lb[-1]:.3f}  {sb:.1f} s")
    out["train"] = {"A": {"trainable": st.trainable(a), "loss": [round(x, 4) for x in la], "seconds": round(sa, 2),
                          "embed_seconds": round(emb_s, 2)},
                    "B": {"trainable": st.trainable(b), "loss": [round(x, 4) for x in lb], "seconds": round(sb, 1)}}

    print("== out-of-fold (5 folds by template; training set only)")
    oofs = {k: st.oof(k, X, Y, G) for k in "AB"}
    for k in "AB":
        print(f"{k} agrees with teacher {st.score(oofs[k], Y)}/{len(Y)} = {st.score(oofs[k], Y) / len(Y):.3f}")
    kind = st.choose(oofs, Y); print("chosen:", kind)
    cap = load("metrics.yaml")["fallback_rate"]["max"]
    print("threshold  to large  agree on the rest")
    for r in st.thresholds(oofs[kind], Y, [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]):
        print(f"{r['th']:<10} {r['fallback']:>3}/{len(Y)}   {r['agree']:.3f}")
    pick, met = st.pick_threshold(oofs[kind], Y, cap=cap)
    print(f"picked {pick['th']}: {pick['fallback']}/{len(Y)} to large ({pick['share']:.0%}), agree {pick['agree']}"
          f"{'' if met else f'  (0.95 not reached within the {cap:.0%} cap)'}")
    out["oof"] = {k: {"agree": st.score(oofs[k], Y), "n": len(Y)} for k in "AB"}
    out["chosen"], out["threshold"] = kind, {**pick, "met_0.95": met, "cap": cap}
    json.dump({k: {"p": [[round(x, 4) for x in p] for p in v], "y": Y} for k, v in oofs.items()},
              open(PROJECT / "results" / "oof.json", "w"))

    print("== held-out sets, scored once against the shop's labels")
    a_shop = st.train_a(*st.training_set("shop")[:2])[0]
    out["held_out"] = compare(a, b, a_shop)

    save_router(kind, a if kind == "A" else b, pick["th"])
    LOG.unlink(missing_ok=True)
    s_srv, s_url = stub.start()
    os.environ["ANTHROPIC_BASE_URL"] = s_url
    api, url = serve(make_app(*load_router()))
    try:
        print("== served on http://127.0.0.1:<free port>, threshold", pick["th"])
        post = client(url)
        for t in EXAMPLES: print(post(t))
        print("empty text:", post("")[0])
        out["system"] = system(post)
        print("latency, round trip over HTTP (local, one machine)")
        out["latency_ms"] = latency(post)
        print("(large = small model + SDK call to the local stub, not a real model's time)")
        log = [json.loads(l) for l in LOG.open()]
        print("log lines", len(log), "keys", sorted(log[0]))
    finally:
        api.should_exit = True; s_srv.shutdown(); s_srv.server_close()
        time.sleep(0.3)
    (PROJECT / "results" / "build.json").write_text(json.dumps(out, indent=1) + "\n")
    print("servers stopped; wrote results/build.json")
    print("Next: evaluate and ship")

if __name__ == "__main__":
    main()
