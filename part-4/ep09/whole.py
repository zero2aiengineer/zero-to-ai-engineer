from pantry import client, MODEL, msgs
import anthropic

try:
    with client.messages.stream(
        model=MODEL, max_tokens=300,
        messages=msgs("Plan three meals."),
    ) as s:
        for text in s.text_stream:
            print(text, end="", flush=True)
        m = s.get_final_message()
    print()
    print(m.stop_reason, m.usage.output_tokens)
except anthropic.APIStatusError as e:
    print("\nstream failed:", e.type)
