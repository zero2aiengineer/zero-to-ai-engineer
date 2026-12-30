"""One-off helper that wrote shared/results_ep17.json, the made-up example
results for Evals #17 (no model was called). Counts were chosen by hand:
146 questions pass on both versions, 34 fail on both, 16 are fixed by the
new prompt and 4 are broken by it; a fixed seed only shuffles their order."""
import json, random
rng = random.Random(17)
ids = [f"q{i:03d}" for i in range(1, 201)]
kinds = ["both_pass"] * 146 + ["both_fail"] * 34 + ["fixed"] * 16 + ["broken"] * 4
rng.shuffle(kinds)
old = {i: int(k in ("both_pass", "broken")) for i, k in zip(ids, kinds)}
new = {i: int(k in ("both_pass", "fixed")) for i, k in zip(ids, kinds)}
note = ("Example results, made up for teaching. Not from a real model. Old and new prompt versions of "
        "Bookshop Helper scored on the same 200 test questions q001-q200; 1 = pass, 0 = fail. "
        "Old passes 150, new 162; 16 questions fixed, 4 broken, 180 unchanged.")
text = ('{\n"_note": ' + json.dumps(note) + ',\n"old": ' + json.dumps(old) +
        ',\n"new": ' + json.dumps(new) + '\n}\n')
open("results_ep17.json", "w").write(text)
