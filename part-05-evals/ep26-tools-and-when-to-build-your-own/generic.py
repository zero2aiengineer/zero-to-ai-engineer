import json
from difflib import SequenceMatcher

replies = json.load(open("replies_v1.json"))
ref = "Delivery to France takes 7-14 working days."
must = "7-14 working days"

def sim(reply):          # generic 0-1 similarity
    return SequenceMatcher(None, ref, reply).ratio()

wrong = replies["c05"]   # example reply
right = "Allow 7-14 working days for France."
