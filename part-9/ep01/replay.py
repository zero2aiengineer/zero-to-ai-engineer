"""Replays every REPL line shown on screen through a real interactive console."""
import code, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
SCENES = {
 "stale": ['from helper import *', 'ask("How long do I have to return a book?")'],
 "broken": ['import json', 'reply = ask("Where is BK-1004?")', 'reply', 'json.loads(reply)'],
 "volume": ['import json, pathlib', 'from router import rows', 'len(rows)', 'rows[0]["text"]', 'len({r["label"] for r in rows})'],
 "embed": ['len(pages)', 'vecs.shape'],
 "retrieve": ['q = "How long do I have to return a book?"', 'search(q, k=2)'],
 "grounded": ['ask_with_help(q)'],
 "instruct": ['r = ask("Where is BK-1004?", system=SYSTEM)', 'json.loads(r)'],
 "validate": ['from typing import Literal', 'from pydantic import BaseModel',
   'LABELS = ("orders", "returns", "delivery", "stock", "account", "other")', 'class Reply(BaseModel):\n    label: Literal[LABELS]\n    reply: str\n',
   'r = ask("Do you ship to France?", system=SYSTEM)', 'r', 'Reply.model_validate_json(r)'],
 "dedupe": ['from router import uniq, groups, tr, te', 'len(rows), len(uniq)', 'len(set(groups))', 'len(tr), len(te)'],
 "fit": ['import numpy as np', 'from router import X, labels, LogisticRegression', 'y = np.array(labels)',
   'clf = LogisticRegression(max_iter=1000, random_state=9)', '_ = clf.fit(X[tr], y[tr])', 'round(clf.score(X[te], y[te]), 3)',
   'int((clf.predict(X[te]) == y[te]).sum())'],
 "cost": ['per_call = 200 * 1.80 / 1e6 + 10 * 9.00 / 1e6', 'round(per_call, 5)', 'round(per_call * 100_000, 2)'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}", flush=True)
    for l in lines:
        print(">>> " + l.replace("\n", "\n... "), flush=True)
        for x in l.split("\n"):
            con.push(x)
