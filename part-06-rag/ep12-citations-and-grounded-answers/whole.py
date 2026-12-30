import sys; sys.path.insert(0, ".")
from grounded import *

FALLBACK = "Let me pass you to our support team."


def reply(q, k=2):
    ids = [i for i, s in search(q, k)]
    answer = generate(augment(q, ids))
    if check(answer, ids):
        return FALLBACK
    return answer


for q in ["How long do I have to return a paperback?",
          "Do you sell audiobooks?", "Is shipping free?"]:
    print(q, "->", reply(q))
