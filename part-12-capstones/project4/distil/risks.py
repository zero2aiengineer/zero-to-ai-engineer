"""Run the six risk checks from plan/risks.yaml (episode 10 linked them; episode 12 runs them).
Part 11's checks are loaded from their files by path and only read local files (model cards in the local
Hugging Face cache, regex rules). R6 starts the router with the large model unreachable (a closed 127.0.0.1
port) and checks that an unsure message goes to the human queue. All data made up."""
import importlib.util, json, os
from .data import LABELS
from .plan import COURSE, check_fallback
from . import fresh, students as st

def from_file(rel, name):
    spec = importlib.util.spec_from_file_location(name, COURSE / rel)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def r1_label_noise(extra):
    """Training labels where the teacher disagrees with the shop (the student copies these)."""
    X, Y, _ = st.training_set("teacher"); _, Ys, _ = st.training_set("shop")
    old = sum(a != b for a, b in zip(Y, Ys)); new = sum(r["teacher"] != r["shop"] for r in extra)
    return {"disagree": old + new, "of": len(X) + len(extra)}

def r3_licence():
    c = from_file("part-11-safety/ep11-copyright-and-training-data/copyright11.py", "copyright11")
    lic, where = c.card_licence("sentence-transformers/all-MiniLM-L6-v2")
    return {"all-MiniLM-L6-v2": lic, "read_from": where}

def r4_personal_data():
    p = from_file("part-11-safety/ep07-privacy-by-design/privacy07.py", "privacy07")
    X = st.training_set("teacher")[0] + [r["text"] for r in fresh.SLICE + fresh.NEW]
    hits = [h for t in X for h in p.detect(t)]
    return {"texts": len(X), "hits": len(hits), "types": sorted({h[0] for h in hits})}

def r6_large_down(folder):
    """Large model unreachable: an unsure message must end in the human queue, not an error."""
    from .serve import free_port, load_router, make_app, serve
    from .build import client
    os.environ["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{free_port()}"   # nothing listens here
    predict, th = load_router(folder)
    unsure = next(r["text"] for r in fresh.NEW if max(predict(r["text"])) < th)
    api, url = serve(make_app(predict, th))
    try:
        return client(url)(unsure)[1]
    finally:
        api.should_exit = True

def run(extra, drift_alerts, folder):
    out = {"R1": r1_label_noise(extra), "R2": {"alerts": drift_alerts}, "R3": r3_licence(),
           "R4": r4_personal_data(), "R5": {"problems": check_fallback()}}
    r = r6_large_down(folder); out["R6"] = {"label": r["label"], "routed_by": r["routed_by"]}
    for k, v in out.items(): print(k, v)
    return out
