import json, os
import anthropic

MODEL = os.environ["MODEL"]
client = anthropic.Anthropic(api_key=os.environ["API_KEY"])
SYSTEM = open("prompts/system.md").read()

replies = {}
for line in open("cases.jsonl"):
    case = json.loads(line)
    msg = client.messages.create(
        model=MODEL, max_tokens=300, system=SYSTEM,
        messages=[{"role": "user",
                   "content": case["question"]}])
    replies[case["id"]] = msg.content[0].text
json.dump(replies, open("replies.json", "w"), indent=2)
print(len(replies), "replies saved")
