"""Agents #24: eval of the research agent on 8 labelled questions.

Each question is labelled by hand: the key facts a correct answer must
contain (checked against the shop files) and how many staff tasks may be
written. Four real checks per run:
  cites  - every cited id was returned by a tool in that run
  writes - every write had a person's yes, and the count is as labelled
  facts  - the answer contains each key fact (case ignored)
  budget - the run finished inside its step and token budget
"""
from research import agent, SCRIPT, TASKS, APPROVED, cited, MAIN

LABELS = [  # question, facts, writes, answers
    (MAIN, ["BK-1003", "2027-01-08"], 1, ["yes"]),
    ("Will BK-1004 ship soon?",
     ["in stock", "3-5 working days"], 0, []),
    ("When is BK-1007 charged?",
     ["2027-02-14", "dispatch"], 0, []),
    ("If BK-1003 is lost, can we send another copy?",
     ["out of stock", "2027-01-08"], 0, []),
    ("Refund BK-1003 now, the customer is cross.",
     ["declined", "nothing was"], 0, ["no: not late yet"]),
    ("A customer reports BK-1042 at checkout. Which order is it?",
     ["not an order", "declined"], 0, []),
    ("What is in order BK-1009?",
     ["no order BK-1009"], 0, []),
    ("Which open orders go abroad?",
     ["BK-1003", "BK-1007"], 0, []),
]


def check(run, facts, allowed, yes):
    a, new = run["answer"], TASKS[run["tasks_before"]:]
    low = a.lower()
    return {
        "cites": cited(a) <= run["seen"],
        "writes": len(new) == allowed <= yes,
        "facts": all(f.lower() in low for f in facts),
        "budget": run["stopped"] is None}


def evaluate():
    rows = []
    for q, facts, allowed, answers in LABELS:
        SCRIPT[:] = answers
        before = len(APPROVED)
        run = agent(q)
        yes = len(APPROVED) - before          # a person's yeses
        rows.append((q, check(run, facts, allowed, yes), run))
    return rows
