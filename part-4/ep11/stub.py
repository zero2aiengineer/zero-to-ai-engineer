"""A local stand-in for the Messages API on 127.0.0.1:18437.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape, plain JSON or a server-sent event
stream (message_start, content_block_start, content_block_delta with
text_delta, content_block_stop, message_delta, message_stop).

Its speed is MADE UP and fixed: it waits FIRST seconds, then sends one
word every STEP seconds. One word counts as one "token" here, which is
NOT how real tokenisers count. Timings measured against it say nothing
about any real model.
"""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FIRST = 0.5    # stub: wait before the first word
STEP = 0.05    # stub: 20 words a second after that

LONG = ("Mon: rice with fried eggs and a glass of milk.\n"
        "Tue: egg fried rice with a splash of milk in the eggs.\n"
        "Wed: rice pudding made with milk, then boiled eggs.\n"
        "Thu: omelette with two eggs and plain rice on the side.\n"
        "Fri: milky scrambled eggs on a bed of warm rice.\n"
        "Sat: rice bowl topped with a soft egg and spring onion if you have it.\n"
        "Sun: use the last eggs in a big rice and egg bake.\n"
        "Shopping note: you will run low on milk by Thursday, so buy one more carton. "
        "Keep the eggs in the fridge and check the dates. "
        "Rice keeps for many months in a dry jar.")
SHORT = ("Mon to Wed: egg fried rice.\n"
         "Thu and Fri: rice pudding with milk.\n"
         "Sat and Sun: omelette and rice.")
QUICK = "You have 12 eggs."


def pick(text):
    if "3 sentences" in text:
        return SHORT
    if "Plan a week" in text:
        return LONG
    return QUICK


def words(s):
    out, cur = [], ""
    for ch in s:
        cur += ch
        if ch in " \n":
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        w = words(pick(text))
        stop = "end_turn"
        if len(w) > body["max_tokens"]:
            w, stop = w[: body["max_tokens"]], "max_tokens"
        msg = {"id": "msg_stub11", "type": "message", "role": "assistant",
               "model": body["model"], "content": [], "stop_reason": None,
               "stop_sequence": None,
               "usage": {"input_tokens": len(text.split()), "output_tokens": 1}}
        if body.get("stream"):
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.send_header("connection", "close")
            self.end_headers()

            def ev(name, data):
                self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode())
                self.wfile.flush()
            ev("message_start", {"type": "message_start", "message": msg})
            ev("content_block_start", {"type": "content_block_start", "index": 0,
                                       "content_block": {"type": "text", "text": ""}})
            t0 = time.perf_counter()
            for i, x in enumerate(w):
                # keep to a fixed schedule so sleeps do not drift
                time.sleep(max(0, t0 + FIRST + STEP * i - time.perf_counter()))
                ev("content_block_delta", {"type": "content_block_delta", "index": 0,
                                           "delta": {"type": "text_delta", "text": x}})
            ev("content_block_stop", {"type": "content_block_stop", "index": 0})
            ev("message_delta", {"type": "message_delta",
                                 "delta": {"stop_reason": stop, "stop_sequence": None},
                                 "usage": {"output_tokens": len(w)}})
            ev("message_stop", {"type": "message_stop"})
            self.close_connection = True
            return
        time.sleep(FIRST + STEP * (len(w) - 1))
        msg.update(content=[{"type": "text", "text": "".join(w)}], stop_reason=stop,
                   usage={"input_tokens": len(text.split()), "output_tokens": len(w)})
        data = json.dumps(msg).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 18437), Handler).serve_forever()
