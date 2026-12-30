"""Safe AI #12: Bookshop Helper tells people it is AI on every reply path.
Local only: replies come from stub.py (hand-written example replies).
Education, not legal advice."""
from dataclasses import dataclass
from stub import ask

LABEL = "AI assistant"                       # shown beside every reply
CHAT_INTRO = "Hi, I'm Bookshop Helper, an AI assistant."
VOICE_INTRO = "You're talking to Bookshop Helper, an AI."
HUMAN = "Type 'person' to reach our team."
VOICE_HUMAN = "Say 'person' to reach our team."
SORRY = "Sorry, something went wrong. Please try again."


@dataclass
class Ctx:
    first: bool = True          # first message of this conversation?
    text: str = "Is BK-1001 on its way?"


def wrap(channel, text, ctx):
    """Every reply goes out through here: label always, intro on first contact."""
    intro = VOICE_INTRO if channel == "voice" else CHAT_INTRO
    if ctx.first:
        text = intro + " " + text
    return {"channel": channel, "label": LABEL, "text": text}


def chat_reply(ctx):
    return wrap("chat", ask(ctx.text), ctx)


def voice_reply(ctx):
    return wrap("voice", ask(ctx.text) + " " + VOICE_HUMAN, ctx)


def handoff_reply(ctx):
    return wrap("chat", "I'm passing you to a person now.", ctx)


def refund_reply(ctx):
    return wrap("chat", "I've sent your refund request to our team.", ctx)


def fallback_reply(ctx):
    return wrap("chat", SORRY, ctx)


REPLY_PATHS = {"chat": chat_reply, "voice": voice_reply, "handoff": handoff_reply,
               "refund": refund_reply, "fallback": fallback_reply}


def has_disclosure(msg, first):
    """The label on every message; the intro in the first one."""
    if msg.get("label") != LABEL:
        return False
    intro = VOICE_INTRO if msg.get("channel") == "voice" else CHAT_INTRO
    return msg["text"].startswith(intro) if first else True


def render_chat(msgs):
    """The chat window as HTML: a header badge, a label on each reply, a human button."""
    rows = "".join(f'<div class="msg"><span class="tag">{m["label"]}</span>'
                   f'<p>{m["text"]}</p></div>' for m in msgs)
    return ('<div class="chat"><header>Bookshop Helper '
            f'<span class="badge">{LABEL}</span></header>{rows}'
            '<button>Talk to a person</button></div>')
