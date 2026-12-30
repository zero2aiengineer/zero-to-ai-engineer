"""Local stand-in for a model client: returns a hand-written example reply.
No network, no key, no model. Shape trimmed to the content text only."""
EXAMPLE_REPLIES = {"Is BK-1001 on its way?":
                   "BK-1001 was delivered on 24 November."}


def ask(text):
    # example reply (hand-written, not from a real model)
    return EXAMPLE_REPLIES.get(text, "Sorry, I can't help with that one.")
