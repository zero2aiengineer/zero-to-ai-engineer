"""Episode 12 data: a NEW held-out set in new styles (never trained or tuned on) and a slice of hard-style
training messages for one attempt to cut the fallback rate. Both are hand-written and made up; labels checked
by hand against plan/system_prompt.txt. The large model's example replies for them are built here (correct ones
copy the label, 5 hand-written mistakes in plan/teacher_mistakes_ep12.yaml) and served by the local stub."""
import collections, hashlib, json, yaml
from .data import PROJECT, LABELS, SETS, norm, template

DATA = PROJECT / "data"
NEW = [json.loads(l) for l in (DATA / "new_style_ep12.jsonl").open()]
SLICE = [json.loads(l) for l in (DATA / "hard_style_train_ep12.jsonl").open()]
REPLIES = PROJECT / "teacher" / "example_replies_ep12.jsonl"

def digest(rows):
    """Fingerprint of the held-out set, written down before any score so later edits would show."""
    return hashlib.sha256("".join(json.dumps(r, sort_keys=True) for r in rows).encode()).hexdigest()[:12]

def build_replies():
    ms = {m["text"]: m for m in yaml.safe_load((PROJECT / "plan" / "teacher_mistakes_ep12.yaml").read_text())}
    rows = [dict(r, set="new") for r in NEW] + [dict(r, set="slice") for r in SLICE]
    assert set(ms) <= {r["text"] for r in rows}
    with REPLIES.open("w") as f:
        for r in rows:
            m = ms.get(r["text"])
            f.write(json.dumps({"text": r["text"], "reply": m["reply"] if m else json.dumps({"label": r["label"]}),
                                "hand_written_mistake": bool(m), "example_reply": True}) + "\n")
    return {"replies": len(rows), "hand_written_mistakes": len(ms)}

def check_new():
    """The new set shares no text and no template with train, test, hard or the training slice."""
    seen = {s: ({norm(r["text"]) for r in SETS[s]}, {template(r["text"]) for r in SETS[s]}) for s in SETS}
    seen["slice"] = ({norm(r["text"]) for r in SLICE}, {template(r["text"]) for r in SLICE})
    overlap = {s: sum(norm(r["text"]) in t or template(r["text"]) in g for r in NEW) for s, (t, g) in seen.items()}
    assert all(r["label"] in LABELS for r in NEW + SLICE)
    return {"messages": len(NEW), "labels": dict(collections.Counter(r["label"] for r in NEW)),
            "styles": dict(collections.Counter(r["style"] for r in NEW)), "overlap": overlap, "sha256_12": digest(NEW)}
