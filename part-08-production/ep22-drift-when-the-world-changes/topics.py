"""Keyword topic rule for logged questions (our own rule, Production #22).
Written before the shop sold audiobooks: it knows four topics, plus other."""
import re
RULES = [("returns", r"return|refund|send .*back|damaged"),
         ("delivery", r"deliver|arrive|shipping|express|post"),
         ("orders", r"order|cancel|track")]


def topic_of(q):
    t = q.lower()
    for name, pat in RULES:
        if re.search(pat, t):
            return name
    return "other"
