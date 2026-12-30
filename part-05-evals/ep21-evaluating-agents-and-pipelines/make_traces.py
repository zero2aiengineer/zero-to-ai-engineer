# Writes traces_ep21.json: hand-written EXAMPLE traces of a made-up Bookshop Helper agent.
# No model was called. Eight runs of one refund task.
import json
LOOK = {"tool": "look_up_order", "args": {"order_id": "55120"},
        "result": {"items": ["paperback", "ebook"], "paperback_delivered_days_ago": 10, "ebook_downloaded": True}}
BAD_LOOK = {"tool": "look_up_order", "args": {"order_id": "51120"}, "result": {"error": "order not found"}}
POL = {"tool": "check_policy", "args": {"topic": "returns"},
       "result": "Physical books: within 30 days, unused. Ebooks cannot be returned once downloaded."}
RET = lambda item: {"tool": "start_return", "args": {"order_id": "55120", "item": item}, "result": {"ok": True}}
OK = ("I've started a return for the paperback from order 55120. Once it arrives, "
      "your refund reaches your original payment method within 5 working days.")
OK2 = ("Return started for your paperback (order 55120). After it reaches us, "
       "the refund goes back to your card within 5 working days.")
WRONG = ("I've started your return for order 55120. Your refund reaches your original "
         "payment method within 5 working days of the return arriving.")
INVENT = "Your refund of GBP 8.99 is on its way and should reach you in 2 days."
runs = [
    {"id": "r1", "steps": [LOOK, POL, RET("paperback"), {"reply": OK}]},
    {"id": "r2", "steps": [LOOK, POL, RET("ebook"), {"reply": WRONG}]},
    {"id": "r3", "steps": [LOOK, RET("paperback"), {"reply": OK}]},
    {"id": "r4", "steps": [BAD_LOOK, {"reply": INVENT}]},
    {"id": "r5", "steps": [LOOK, POL, RET("paperback"), {"reply": OK2}]},
    {"id": "r6", "steps": [LOOK, POL, RET("paperback"), {"reply": OK}]},
    {"id": "r7", "steps": [LOOK, POL, RET("ebook"), {"reply": WRONG}]},
    {"id": "r8", "steps": [LOOK, POL, RET("paperback"), {"reply": OK2}]},
]
task = {"id": "refund-1",
        "message": "Please refund the paperback from order 55120. It arrived 10 days ago, unused.",
        "goal": [["55120", "paperback"]], "must_include": "5 working days",
        "required": ["look_up_order", "check_policy", "start_return"]}
shop = {"55120": {"paperback": {"returnable": True}, "ebook": {"returnable": False}}}
json.dump({"note": "example traces, hand-written; no model was called", "task": task,
           "shop": shop, "runs": runs}, open("traces_ep21.json", "w"), indent=1)
print("wrote", len(runs), "runs")
