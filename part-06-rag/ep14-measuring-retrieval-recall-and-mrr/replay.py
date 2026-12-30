# Replays every REPL line shown on screen through code.InteractiveConsole.
import code, io, contextlib, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
SPAIN = 'q = "How long does delivery to Spain take?"'
CARD = 'q = "Card declined, what now?"'
TWO = 'q = "Is delivery free, and how long does UK delivery take?"'
sessions = {
 "two-qs": ['from search import keyword, meaning', 'from metrics import rank',
            SPAIN, 'g = ["delivery-international"]', 'rank(keyword(q), g), rank(meaning(q), g)',
            CARD, 'g = ["known-issues"]', 'rank(keyword(q), g), rank(meaning(q), g)'],
 "gold": ['from metrics import load', 'qs = load("questions.jsonl")', 'len(qs)', 'qs[0]["question"]', 'qs[0]["gold"]'],
 "rank": ['from search import keyword, meaning', 'from metrics import ranks', 'ranks(keyword)', 'ranks(meaning)'],
 "recall": ['from search import keyword, meaning', 'from metrics import recall', 'round(recall(keyword, 3), 3)', 'round(recall(meaning, 3), 3)'],
 "kvals": ['from search import keyword, meaning', 'from metrics import recall',
           'for k in (1, 3, 5, 10):\n    print(k, round(recall(keyword, k), 3),\n          round(recall(meaning, k), 3))\n'],
 "twogold": ['from search import keyword, meaning', 'from metrics import recall_at_k, rr', TWO,
             'g = ["delivery-cost", "delivery-uk"]', 'keyword(q)[:3]', 'recall_at_k(keyword(q), g, 3)', 'recall_at_k(meaning(q), g, 3)'],
 "mrr": ['from search import keyword, meaning', 'from metrics import mrr', '1/1, 1/2, 1/5, 1/7', 'round(mrr(keyword), 3)', 'round(mrr(meaning), 3)'],
 "compare": ['from search import keyword, meaning', 'from metrics import recall_at_k, rr', SPAIN, 'g = ["delivery-international"]',
             'recall_at_k(meaning(q), g, 3), rr(meaning(q), g)', TWO, 'g = ["delivery-cost", "delivery-uk"]',
             'recall_at_k(keyword(q), g, 3), rr(keyword(q), g)'],
 "misses": ['from search import keyword', 'from metrics import qs, rank',
            'for d in qs:\n    r = keyword(d["question"])\n    x = rank(r, d["gold"])\n    if x > 1:\n        print(d["id"], x, r[0])\n'],
 "tiny": ['round(1 / 12, 3)', 'round(8 / 12, 3), round(9 / 12, 3)'],
}
for name, lines in sessions.items():
    con = code.InteractiveConsole()
    print("=====", name)
    for l in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for sub in l.split("\n"):
                con.push(sub)
        print(">>> " + l.rstrip("\n").replace("\n", "\n... "))
        print(buf.getvalue(), end="")
