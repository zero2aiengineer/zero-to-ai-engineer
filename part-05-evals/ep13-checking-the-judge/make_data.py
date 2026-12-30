"""Writes the made-up example labels and example judge verdicts used in Evals #13. Fixed seed; no model is called."""
import json, random
rng = random.Random(13)
# 200 replies you labelled yourself: 140 pass, 60 fail.
# An imagined judge passes 126 of your 140 passes and fails 51 of your 60 fails.
pairs = [("P", "P")] * 126 + [("P", "F")] * 14 + [("F", "F")] * 51 + [("F", "P")] * 9
rng.shuffle(pairs)
json.dump({"_note": "Example labels and example verdicts, made up for teaching (fixed seed). "
           "human = your own pass/fail labels on 200 replies; judge = what an imagined judge said "
           "to 'Does the reply match the policy?' for the same replies. Not real data; no model was called.",
           "human": "".join(h for h, _ in pairs), "judge": "".join(j for _, j in pairs)},
          open("labels_200.json", "w"), indent=1)
batch = list("P" * 800 + "F" * 200)
rng.shuffle(batch)
json.dump({"_note": "Example verdicts, made up for teaching (fixed seed): an imagined judge's verdicts on 1,000 "
           "unlabelled replies. Not real data; no model was called.", "verdicts": "".join(batch)},
          open("batch.json", "w"), indent=1)
