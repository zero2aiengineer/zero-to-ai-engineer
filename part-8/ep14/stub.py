"""A local stand-in for the Messages API on 127.0.0.1:8914 (Production #14).

It never calls a real model. Replies are hand-written "example reply" bodies in
the documented response shape. To show how a prompt edit changes answers, this
stub reacts to a few phrases in the system prompt, by hand-written rules:
  - "Use only the data given" missing: it adds a made-up promise ("should
    arrive tomorrow") that is not in the data.
  - "Be warm" present: it starts with "Thanks for asking!".
  - "one short sentence" present: it drops the restock date from stock replies.
A real model is not this predictable; the rules only make the demo repeatable.
Token counts are example values.
"""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def reply(system, user):
    strict = "Use only the data given" in system
    warm = "Be warm" in system
    short = "one short sentence" in system
    data = json.loads(user.split("Data: ", 1)[1].split("\n", 1)[0])
    if "error" in data:
        text = ("I don't know that order. Ids look like BK-1001." if strict
                else "It is on its way and should arrive tomorrow.")
    elif "status" in data:
        s = data["status"]
        text = f"{data['id']} is {s}."
        if s != "delivered" and not strict:
            text = f"{data['id']} is {s} and should arrive tomorrow."
    else:
        text = f"{data['title']} has {data['in_stock']} in stock."
        if data["in_stock"] == 0:
            text = f"{data['title']} is out of stock."
            if data.get("restock") and not short:
                text += f" More due {data['restock']}."
    return ("Thanks for asking! " if warm else "") + text


class Handler(BaseHTTPRequestHandler):
    n = 0

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Handler.n += 1
        text = reply(body.get("system", ""), body["messages"][-1]["content"])
        out = {"id": f"msg_example{Handler.n:04d}", "type": "message",
               "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 60, "output_tokens": 12}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8914), Handler).serve_forever()
