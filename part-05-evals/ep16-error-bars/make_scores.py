# Writes scores_ep16.json: 400 hand-made example verdicts (1 = pass, 0 = fail), exactly 340 passes.
import json, random
random.seed(16)
s = [1] * 340 + [0] * 60
random.shuffle(s)
json.dump({"_note": "example verdicts: 400 made-up pass/fail results for Bookshop Helper (1 = pass); no model was called",
           "scores": s}, open("scores_ep16.json", "w"))
