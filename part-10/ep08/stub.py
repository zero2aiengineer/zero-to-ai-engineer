"""Local stand-in on 127.0.0.1:8108 for two hosted APIs (See and Hear #8).
Never calls a real model and never really listens to the audio.
  POST /v1/audio/transcriptions  speech-to-text, documented JSON shape
                                 {"text": ..., "languages": [{"code": "en"}]};
                                 the text is a hand-written example reply picked
                                 by file name.
  POST /v1/messages              Messages API shape: a tool_use block, or a text
                                 reply (whole, or streamed as server-sent events).
DELAYS ARE MADE UP (time.sleep) so the pipeline has something to measure:
  STT 0.40 s; LLM tool call 0.50 s; LLM reply: 0.50 s to the first word, then
  0.03 s per word. Token counts are example values."""
import json, re, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
STT_DELAY, TOOL_DELAY, FIRST, PER_WORD = 0.40, 0.50, 0.50, 0.03
HEARD = {"customer.wav": "Hello. Where is my order BK-1003?",
         "refund.wav": "Please refund order BK-1001.",
         "yes.wav": "Yes, please.", "unsure.wav": "Hmm, I'm not sure.",
         "stop.wav": "Wait, stop."}

def reply_for(result):
    if result.get("status") == "dispatched":
        return (f"Good news! Order {result['id']}, {result['items'][0]['title']}, has been dispatched. "
                "It is going by international shipping, so it can take a little longer. "
                "Is there anything else I can help with?")
    if result.get("ok"):
        return f"Done. Refund {result['ref']} for {result['refunded_gbp']} pounds is on its way."
    return "Okay. I have not refunded anything. Is there anything else I can help with?"

def message(model, content, stop):
    return {"id": "msg_stub08", "type": "message", "role": "assistant", "model": model,
            "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 300, "output_tokens": 60}}   # example values

class H(BaseHTTPRequestHandler):
    def send(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["content-length"]))
        if self.path.endswith("/audio/transcriptions"):
            name = re.search(rb'filename="([^"]+)"', raw).group(1).decode().split("/")[-1]
            time.sleep(STT_DELAY)
            return self.send({"text": HEARD[name], "languages": [{"code": "en"}]})
        body = json.loads(raw)
        last = body["messages"][-1]["content"]
        if isinstance(last, str):                      # the customer's words: ask for a tool
            time.sleep(TOOL_DELAY)
            oid = re.search(r"BK-\d{4}", last).group(0)
            if "refund" in last.lower():
                call = {"name": "issue_refund", "input": {"order_id": oid, "amount_gbp": 13.98}}
            else:
                call = {"name": "get_order", "input": {"order_id": oid}}
            block = {"type": "tool_use", "id": "toolu_stub08", **call}
            return self.send(message(body["model"], [block], "tool_use"))
        result = json.loads(last[0]["content"])        # a tool_result came back
        words = reply_for(result).split(" ")
        if not body.get("stream"):
            time.sleep(FIRST + PER_WORD * len(words))
            return self.send(message(body["model"], [{"type": "text", "text": " ".join(words)}], "end_turn"))
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        def ev(name, data):
            self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode()); self.wfile.flush()
        start = message(body["model"], [], None); start["stop_reason"] = None
        ev("message_start", {"type": "message_start", "message": start})
        ev("content_block_start", {"type": "content_block_start", "index": 0,
                                   "content_block": {"type": "text", "text": ""}})
        time.sleep(FIRST)
        for i, w in enumerate(words):
            ev("content_block_delta", {"type": "content_block_delta", "index": 0,
               "delta": {"type": "text_delta", "text": (" " if i else "") + w}})
            time.sleep(PER_WORD)
        ev("content_block_stop", {"type": "content_block_stop", "index": 0})
        ev("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                             "usage": {"output_tokens": 60}})
        ev("message_stop", {"type": "message_stop"})

    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", 8108), H).serve_forever()
