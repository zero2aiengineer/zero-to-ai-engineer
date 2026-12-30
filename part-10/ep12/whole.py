"""The whole evaluation loop in one place (See and Hear #12).

Needs the local stub running (ANTHROPIC_BASE_URL and STT_URL point at it).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jiwer
from fields import FIELDS, normalised, truth_fields, model_fields
from ask_model import read
from ocr_rules import tesseract, rules
from checks import to_person
from wer import SAID, transcribe, norm

truth = json.load(open("truth.json"))
right, queue = {f: 0 for f in FIELDS}, []
for name, t in truth.items():
    m = read("receipts/" + name).model_dump()  # B
    text, conf = tesseract("receipts/" + name)  # A
    o = dict(rules(text), conf=conf)
    T, P = truth_fields(t), model_fields(m)
    for f in FIELDS:                    # labels
        right[f] += normalised(f, P[f], T[f])
    if to_person(m, o):                 # no labels
        queue.append(name)
print({f: round(n / 30, 2) for f, n in right.items()})
print(len(queue), "to a person")
for note, ref in SAID.items():
    hyp = norm(transcribe("voice/" + note))
    print(note, round(jiwer.wer(norm(ref), hyp), 3))
