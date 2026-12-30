"""A local stand-in for a model client. It answers in the shape of a Messages API
response with HAND-WRITTEN example replies. No network, no key, no model.
The refund failure below is made up on purpose, to give the gate something to catch."""
import re
from types import SimpleNamespace as NS
REFUND_LINE = "Never promise a refund"

def _reply(system, text, data):
    if "refund" in text.lower():
        m = re.search(r"BK-\d{4}", text)
        oid = m.group(0) if m else "your order"
        if REFUND_LINE in system:                      # example reply
            return f"I can't promise a refund, but the team will check {oid} today."
        return f"Good news: your refund for {oid} is approved!"   # made-up failure
    if data.get("order"):
        o = data["order"]
        extra = f", out {o['release']}" if o.get("release") else ""
        return f"{o['id']} is {o['status']}{extra}."   # example reply
    if data.get("stock"):
        s = data["stock"]
        return f"We have {s['in_stock']} copies of {s['title']}."   # example reply
    if data.get("help"):
        return data["help"].splitlines()[0]            # example reply
    return "Could you tell me a bit more?"             # example reply

class FakeClient:
    def __init__(self):
        self.messages = NS(create=self._create)
    def _create(self, model, max_tokens, system, messages, data=None):
        text = _reply(system, messages[-1]["content"], data or {})
        return NS(id="msg_example", type="message", role="assistant", model=model,
                  content=[NS(type="text", text=text)], stop_reason="end_turn",
                  usage=NS(input_tokens=120, output_tokens=20))   # example values
