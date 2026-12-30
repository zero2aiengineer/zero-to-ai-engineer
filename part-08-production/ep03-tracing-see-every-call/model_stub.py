"""A local stand-in for a model call. It never calls a real model.
Each reply is a hand-written EXAMPLE REPLY in the Messages API response
shape (content blocks, stop_reason, usage). The sleep is MADE-UP latency,
and the token counts are example values."""
import os, time

MODEL = os.environ["MODEL"]          # pick a real ID from the models page
MADE_UP_LATENCY = {1: 0.35, 2: 0.55}  # seconds, made up


def create(messages, step):
    time.sleep(MADE_UP_LATENCY[step])
    if step == 1:     # example reply: ask for the order tool
        content = [{"type": "tool_use", "id": "toolu_ex01",
                    "name": "get_order",
                    "input": {"order_id": "BK-1001"}}]
        stop = "tool_use"
    else:             # example reply: answer from the first help page
        prompt = messages[-1]["content"]
        first = prompt.split("PAGE:")[1]
        if "14 days" in first:
            text = ("Sorry, BK-1001 arrived on 2026-11-24, "
                    "so the 14-day return window has closed.")
        else:
            text = ("Yes. BK-1001 arrived on 2026-11-24, and "
                    "today is the last day of the 30-day window.")
        content = [{"type": "text", "text": text}]
        stop = "end_turn"
    return {"id": f"msg_ex0{step}", "type": "message",
            "role": "assistant", "model": MODEL, "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 300 * step,      # example values
                      "output_tokens": 40}}
