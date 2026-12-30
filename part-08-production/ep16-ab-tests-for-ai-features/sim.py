"""SIMULATED, MADE-UP users for Production #16. Not real people.
Each user arrives on one of 14 days, asks 1-3 questions through the real
local service, then (made-up behaviour) either asks for a human or not,
and sometimes complains. True rates are made up and fixed here."""
import random
from concurrent.futures import ThreadPoolExecutor
from client import ask, post

TRUE_RESOLVED = {"help-v1": 0.60, "help-v2": 0.65}     # made up
TRUE_COMPLAIN = {"help-v1": 0.010, "help-v2": 0.011}   # made up
QS = ["Can I return a book?", "Where is my order?", "Gift cards?"]


def one_user(args):
    exp, uid, seed = args
    rng = random.Random(seed)
    day = rng.randint(1, 14)
    for _ in range(rng.randint(1, 3)):
        r = ask(uid, rng.choice(QS), exp=exp, day=day)
    if rng.random() > TRUE_RESOLVED[r["prompt"]]:
        post("/event", exp=exp, day=day, customer=uid, kind="human")
    if rng.random() < TRUE_COMPLAIN[r["prompt"]]:
        post("/event", exp=exp, day=day, customer=uid, kind="complaint")
    return r["variant"]


def run(exp, n_users, seed):
    jobs = [(exp, f"U{i:05d}", seed * 100_000 + i) for i in range(n_users)]
    with ThreadPoolExecutor(32) as pool:
        return list(pool.map(one_user, jobs))
