from helpcentre import embed, search_vec
from rewrite import rewrite, hyde
from chats import CHATS
def retrieve(chat, k=3):
    q = rewrite(chat)            # standalone query
    doc = hyde(q)                # a fake answer
    v = (embed(doc) + embed(q)) / 2
    return search_vec(v, k)      # real pages
chat = CHATS[1][1]               # "...Madrid?"
print(rewrite(chat))
for page, score in retrieve(chat):
    print(page, score)
