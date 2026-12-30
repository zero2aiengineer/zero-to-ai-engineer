from find import terms, search
from chunk import by_size, by_heading
from bot import ask

def chunks(text, size=200):
    out = []
    for sec in by_heading(text):
        out += by_size(sec, size)
    return out

q = "Can I replace a lost gift card?"
hits = search(q, chunks(terms))
print(hits)
print(ask(q, hits))  # example reply
