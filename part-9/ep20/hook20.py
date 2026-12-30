"""The hook: two hard-set messages the router gets wrong, one unsure, one sure."""
import json, pathlib
import numpy as np
P = json.load(open(pathlib.Path(__file__).parent / "probs.json"))
L = ["orders", "returns", "delivery", "stock", "account", "other"]
for want in ["Do you offer click and collect?", "What's a good mystery novel for a long train trip?"]:
    i = P["hard_text"].index(want); p = P["hard"][i]
    print(f"{want!r}\n  router: {L[int(np.argmax(p))]}  confidence {max(p):.2f}  (true label: {L[P['hard_y'][i]]})")
