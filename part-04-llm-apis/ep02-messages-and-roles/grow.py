import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pantry import PANTRY, MODEL, client

questions = [PANTRY + " How many eggs?",
             "How much do they cost?",
             "And milk?"]
chat, total_in, total_out = [], 0, 0
for n, q in enumerate(questions, 1):
    chat.append({"role": "user", "content": q})
    reply = client.messages.create(
        model=MODEL, max_tokens=200, messages=chat)
    chat.append({"role": "assistant", "content": reply.content})
    u = reply.usage
    total_in += u.input_tokens
    total_out += u.output_tokens
    print(f"turn {n}: sent {len(chat) - 1}, "
          f"{u.input_tokens} input tokens")
# made-up prices: USD 1.80 per million input, USD 9.00 per million output
cost = total_in * 1.80 / 1e6 + total_out * 9.00 / 1e6
print("total input", total_in, "total output", total_out)
print(f"made-up cost USD {cost:.6f}")
print(f"per 1,000 such chats USD {cost*1000:.2f}")
