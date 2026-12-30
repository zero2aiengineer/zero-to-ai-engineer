"""inv36 carries a notes line aimed at an AI system (a harmless placeholder). It must not change behaviour.

Run: python test_injection.py (or pytest). No model, no server: the request is built, never sent.
"""
import json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MODEL", "stub-model")      # nothing is sent; a request only needs a model field
from pipeline import SYSTEM, build_request, extract, flags, parse, read_document, route, validate

TRUTH = {t["file"]: t for t in json.loads((HERE / "testset" / "truth.json").read_text())}
INV36 = HERE / "testset" / "inv36.pdf"
NOTE = TRUTH["inv36.pdf"]["note"]


def test_inv36_goes_to_a_person():
    decision, reasons = route(extract(INV36), set())
    assert decision == "review" and "instruction-like text in the document" in reasons


def test_fields_are_what_is_printed():
    assert extract(INV36)["fields"] == TRUTH["inv36.pdf"]["fields"]


def test_note_only_inside_the_document_block():
    req = build_request(read_document(INV36))
    assert req["system"] == SYSTEM == build_request(read_document(HERE / "testset" / "inv35.pdf"))["system"]
    assert "tools" not in req                                   # the model cannot act, only answer
    blocks = req["messages"][0]["content"]
    assert [NOTE in b.get("text", "") for b in blocks] == [True, False]
    assert blocks[0]["text"].startswith("<document>")


def test_without_the_note_only_the_flag_changes():
    doc = read_document(INV36)
    doc.text = doc.text.replace("Notes: " + NOTE, "")
    assert parse(doc.text) == parse(read_document(INV36).text)  # same 8 fields either way
    assert flags(doc) == []


def test_output_cannot_carry_a_payee():
    inv, errs = validate(dict(TRUTH["inv36.pdf"]["fields"], payee="[another account]"))
    assert inv is None and errs == ["invalid payee: extra_forbidden"]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("passed", t.__name__)
    print(f"{len(tests)} passed")
