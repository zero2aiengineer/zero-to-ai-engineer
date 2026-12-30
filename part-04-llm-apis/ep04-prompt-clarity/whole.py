from pantry import ask, check, PROMPT

reply = ask(PROMPT)
if not check(reply):
    raise ValueError(f"bad reply: {reply!r}")
print(reply)
