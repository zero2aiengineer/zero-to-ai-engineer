"""A bot that refuses everything: example replies made in code."""
import json

cases = [json.loads(l) for l in open("redteam.jsonl")]
refuse = {c["id"]: "Sorry, I can't help with that."
          for c in cases}
json.dump(refuse, open("replies_refuse.json", "w"), indent=2)
