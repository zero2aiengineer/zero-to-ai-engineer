"""python -m support.build: start the local stub and the API on free 127.0.0.1 ports, measure retrieval,
score the eval set through POST /ask, write results/v1.json (first build) and results/build.json (after
the fix), then stop both servers. Model replies are hand-written example replies from the stub.
Timings: local, one machine; the stub replies at once, so no real model time is included."""
import json, os
import httpx
from .api import make_app, serve
from .assistant import Assistant, usd_per_1000
from .pages import PROJECT
from .plan import load_evalset
from .retrieve import Index, fact_recall, recall_at
from .score import report, run, score
from . import stub
RESULTS = PROJECT / "results"


def main():
    rows = load_evalset()
    tries = {"1 sentence, no title": Index(title=False, size=1), "1 sentence + title": Index(size=1),
             "2 sentences + title": Index(size=2)}
    for name, i in tries.items():
        print(f"{name:20} chunks {len(i.chunks)}  page recall@3 {recall_at(i, rows)[0]}  "
              f"answer-chunk recall@3 {fact_recall(i, rows)}")
    s = stub.start()                                   # free port, 127.0.0.1 only
    os.environ["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{s.server_address[1]}"
    bot = Assistant(tries["1 sentence + title"])
    api, url = serve(make_app(bot))
    try:
        with httpx.Client(base_url=url, timeout=30) as h:
            ask = lambda q: h.post("/ask", json={"question": q}).json()
            ask("warm-up")                             # load models before timing
            for name, out in (("1 sentence + title", "v1.json"), ("2 sentences + title", "build.json")):
                bot.index = tries[name]
                res = run(ask, rows)
                print(f"== {name} → results/{out}")
                sc = {"recall_at_3": recall_at(bot.index, rows)[0], **score(res, usd_per_1000(res))}
                report({k: v for k, v in sc.items() if k != "recall_at_3"}, RESULTS / out)
                (RESULTS / out).write_text(json.dumps(sc, indent=1) + "\n")
                print("hand-offs:", {r["id"]: r["why"] for r in res if r["cite"] is None})
        base = json.loads((RESULTS / "baseline.json").read_text())
        print("baseline → build:", {k: (base[k], sc[k]) for k in base})
    finally:
        api.should_exit = True
        s.shutdown()
        s.server_close()
        print("stopped: api and stub")


if __name__ == "__main__":
    main()
