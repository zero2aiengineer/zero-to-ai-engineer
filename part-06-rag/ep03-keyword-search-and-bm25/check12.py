import json
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "bm25_help.py")).read())
first = 0
for line in open("questions.jsonl"):
    d = json.loads(line)
    s = bm25.get_scores(tokens(d["question"]))
    top = ids[s.argmax()]
    first += top == d["gold"][0]
    if top != d["gold"][0]:
        print(d["id"], "got", top, "want", d["gold"][0])
print("right page first:", first, "of 12")
