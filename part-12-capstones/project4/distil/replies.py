"""Build teacher/example_replies.jsonl: one EXAMPLE REPLY per message for the local stub.
Correct replies copy the shop's label; the hand-written mistakes come from plan/teacher_mistakes.yaml."""
import json, yaml
from .data import PROJECT, SETS

FILE = PROJECT / "teacher" / "example_replies.jsonl"

def build():
    mistakes = {m["text"]: m for m in yaml.safe_load((PROJECT / "plan" / "teacher_mistakes.yaml").read_text())}
    out, used = [], set()
    for split in ("train", "test", "hard"):
        for r in SETS[split]:
            m = mistakes.get(r["text"])
            if m: used.add(r["text"])
            out.append({"text": r["text"], "reply": m["reply"] if m else json.dumps({"label": r["label"]}),
                        "hand_written_mistake": bool(m), "example_reply": True})
    missing = sorted(set(mistakes) - used)
    assert not missing, f"mistakes for unknown messages: {missing}"
    FILE.write_text("".join(json.dumps(o) + "\n" for o in out))
    return {"replies": len(out), "hand_written_mistakes": len(used)}
