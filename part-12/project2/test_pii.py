"""Personal data from sole traders (Capstone #6): Marsh Lane Press (Ada Marsh) and Harbour Light Books (Rosa Quill)
print a personal name, phone and email. Reads a finished RULES=v2 run (RUN_DIRS). Requests are built, never sent.
Part 11 #7 (privacy by design), Part 8 #4 (logging safely) and #20 (retention). Education, not legal advice.
"""
import json, os, pathlib, re, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MODEL", "stub-model")
from obs import EMAIL, PHONE
import pipeline
from pipeline import build_request, read_document
pipeline.RULES = "v2"          # these tests check the release rules, whatever RULES the caller set
from retention import purge

RUNS = [pathlib.Path(p) for p in os.environ.get("RUN_DIRS", "").split()]
PERSONAL = ["Ada Marsh", "Rosa Quill", "07700 900123", "07700 900456", "ada.marsh@example.com", "rosa.quill@example.com"]


def test_logs_hold_no_personal_data():
    for run in RUNS:
        text = (run / "log.jsonl").read_text()
        assert text and not [p for p in PERSONAL if p in text], run


def test_logs_are_allow_listed_json():
    for run in RUNS:
        for line in (run / "log.jsonl").read_text().splitlines():
            rec = json.loads(line)
            assert "fields" not in rec and "text" not in rec


def test_requests_carry_no_phone_or_email():
    for run in RUNS:
        folder = json.loads((run / "run.json").read_text())["docs"]
        for t in json.loads((HERE / folder / "truth.json").read_text()):
            if t["personal_data"] and t["kind"] == "text":
                sent = build_request(read_document(HERE / folder / t["file"]))["messages"][0]["content"][0]["text"]
                assert not PHONE.search(sent) and not EMAIL.search(sent), t["file"]


def test_review_queue_keeps_only_fields_and_reasons():
    for run in RUNS:
        for line in (run / "review_queue.jsonl").read_text().splitlines():
            assert set(json.loads(line)) == {"file", "reasons", "fields"}


def test_retention_deletes_only_old_files():
    with tempfile.TemporaryDirectory() as d:
        now = time.time()
        for name, age in (("old.pdf", 31), ("new.pdf", 2)):
            p = pathlib.Path(d) / name
            p.write_bytes(b"%PDF made-up")
            os.utime(p, (now - age * 86400, now - age * 86400))
        assert purge(d, 30, now) == ["old.pdf"] and [p.name for p in pathlib.Path(d).iterdir()] == ["new.pdf"]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("passed", t.__name__)
    print(f"{len(tests)} passed")
