import json
cases = {c["id"]: c for c in
         map(json.loads, open("cases.jsonl"))}
replies = json.load(open("replies_ep11.json"))
labels = json.load(open("labels_ep11.json"))
ids = [i for i in replies if i != "_note"]
