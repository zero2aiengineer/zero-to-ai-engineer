"""Release v1 of the helper: the fallback path skipped wrap() (the bug the test finds)."""
from helper import *          # noqa: F401,F403
from helper import REPLY_PATHS, SORRY


def fallback_reply(ctx):
    return {"channel": "chat", "text": SORRY}   # bug: no label, no intro


REPLY_PATHS = {**REPLY_PATHS, "fallback": fallback_reply}
