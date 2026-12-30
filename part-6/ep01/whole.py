from help import pages, search
from tokens import count
from bot import ask, build

q = "What does error BK-1042 mean?"
everything = list(pages.values())
top = [pages[i] for i, _ in search(q)]

n_all = count(build(q, everything))
n_top = count(build(q, top))
print(n_all, n_top)
print(ask(q, top))  # example reply (local stub)
