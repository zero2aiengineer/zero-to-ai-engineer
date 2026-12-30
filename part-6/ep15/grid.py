import json
from helpcentre import pages, search
from measure import faithfulness, relevance, gen_questions, cosines
D = json.load(open("replies_ep15.json"))
q = D["question"]
top = search(q)
print(top)
context = "\n\n".join(pages[i] for i, _ in top)
for k, a in D["replies"].items():
    print(k, faithfulness(a, context), relevance(q, a), cosines(q, gen_questions(a)))
