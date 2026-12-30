"""Pantry Chat: a terminal chat app in 50 lines."""
import os
import anthropic

MODEL = os.environ["MODEL"]  # a current model ID
PRICE_IN, PRICE_OUT = 1.80, 9.00  # made-up USD per 1M
SYSTEM = ("Answer in one short sentence, only from "
          "this pantry: eggs 12 USD 3.20, milk 2 "
          "USD 1.10, rice 1 USD 4.50.")

client = anthropic.Anthropic(max_retries=3)
history = []
tokens_in = tokens_out = cost = 0

print("Pantry Chat. Type quit to stop.")
while True:
    try:
        question = input("you> ").strip()
    except EOFError:
        break
    if question.lower() in ("quit", "exit"):
        break
    if not question:
        continue
    history.append({"role": "user",
                    "content": question})
    print("bot> ", end="", flush=True)
    try:
        with client.messages.stream(
            model=MODEL, max_tokens=300,
            system=SYSTEM, messages=history,
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
            reply = stream.get_final_message()
    except anthropic.APIError as e:
        history.pop()  # drop the unanswered turn
        print(f"\n[error: {e.message}]")
        continue
    answer = reply.content[0].text
    history.append({"role": "assistant",
                    "content": answer})
    tokens_in += reply.usage.input_tokens
    tokens_out += reply.usage.output_tokens
    cost = (tokens_in * PRICE_IN
            + tokens_out * PRICE_OUT) / 1_000_000
    print(f"\n  [{tokens_in} in, {tokens_out} out,"
          f" USD {cost:.6f} at made-up prices]")
print(f"Bye. Total USD {cost:.6f} (made-up prices)")
