"""Replay every REPL line shown in Production #22. Usage: replay.py <part>"""
import code, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
LINES = {
    "hook": [
        "from client import ask",
        "r = ask('Is delivery free?')",
        "r['reply'], r['index_built']",
        "from pages import read_pages, LIVE",
        "page = read_pages(LIVE)['delivery-cost']",
        "page['updated'], page['text'][:42]",
        "ask('Do you sell audiobooks?')['reply']",
    ],
    "weeks": [
        "import sqlite3; db = sqlite3.connect('weeks.db')",
        "from drift import *",
        "topic_mix(db)",
        "t = counts(db); t",
        "chi2(t)  # statistic, dof, p-value",
        "chi2([row[:3] for row in t])  # leave out other",
        "b, n = questions(db, 'base'), questions(db, 'now')",
        "len(b), len(n)",
        "centroid_distance(*split(b))  # base vs base",
        "centroid_distance(*split(n))  # now vs now",
        "centroid_distance(b, n)       # base vs now",
        "least_like(b, n)",
    ],
    "stale": [
        "from drift import stale_pages",
        "stale_pages('index_20261130.json', 'help_v2')",
        "from pages import build_index, LIVE",
        "build_index(LIVE, '2026-12-23', 'index_20261223.json')",
        "stale_pages('index_20261223.json', 'help_v2')",
    ],
    "fresh": [
        "from client import ask",
        "ask('Is delivery free?')['reply']",
        "ask('Do you sell audiobooks?')['reply']",
    ],
    "modelb": [
        "from client import ask",
        "r = ask('How long does delivery to France take?')",
        "r['model'], r['reply']",
        "ask('Can I cancel my order?')['reply']",
    ],
    "n18": ["from nightly import night",
            "old = ('stub-model-a', 'index_20261130.json')",
            "night('2026-12-18', 'cases.jsonl', *old)"],
    "n20": ["from nightly import night",
            "old = ('stub-model-a', 'index_20261130.json')",
            "night('2026-12-20', 'cases_v2.jsonl', *old)"],
    "n22": ["from nightly import night",
            "old = ('stub-model-a', 'index_20261130.json')",
            "night('2026-12-22', 'cases_v2.jsonl', *old)"],
    "n24": ["from nightly import night, history",
            "new = ('stub-model-a', 'index_20261223.json')",
            "night('2026-12-24', 'cases_v3.jsonl', *new)",
            "history()"],
}
con = code.InteractiveConsole()
more = False
for line in LINES[sys.argv[1]]:
    print(("... " if more else ">>> ") + line)
    more = con.push(line)
