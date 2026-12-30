from rag import load_pages, build_index, retrieve
from rag import augment, generate

pages = load_pages("help")
pages = {i: p for i, p in pages.items()
         if p.get("status") != "archived"}
index = build_index(pages)        # 1 index

def ask(q, k=2):
    top = retrieve(q, index, k)   # 2 retrieve
    ids = [i for i, s in top]     #   top k
    print("pages:", ids)          # check it
    prompt = augment(q, ids, pages)  # 3 augment
    answer = generate(prompt)     # 4 generate
    print("answer:", answer)
    return answer

ask("How many days to return a paperback?")
