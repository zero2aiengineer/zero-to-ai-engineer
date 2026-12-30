"""A local stand-in for the Message Batches API on 127.0.0.1:18913.

It never calls a real model. It imitates the documented flow:
  POST /v1/messages/batches             -> batch, processing_status "in_progress"
  GET  /v1/messages/batches/{id}        -> same batch; "ended" from the 2nd check on
  GET  /v1/messages/batches/{id}/results -> .jsonl, one result per line
Replies are hand-written "example replies". Token counts are example values.
Results come back in a different order from the requests on purpose (the docs
say results "can be returned in any order"). The stub marks the request with
custom_id "q-2" as errored (api_error) so the video can show an errored result.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18913
BID = "msgbatch_stub13"
REPLIES = {  # example replies, hand-written
    "How many eggs?": "There are 12 eggs.",
    "Is there milk?": "Yes, 2 milk, USD 1.10 each.",
}
STATE = {"requests": [], "checks": 0}


def batch(ended):
    n = len(STATE["requests"])
    errored = sum(r["custom_id"] == "q-2" for r in STATE["requests"])
    counts = {"processing": 0 if ended else n,
              "succeeded": n - errored if ended else 0,
              "errored": errored if ended else 0,
              "canceled": 0, "expired": 0}
    return {"id": BID, "type": "message_batch",
            "processing_status": "ended" if ended else "in_progress",
            "request_counts": counts,
            "ended_at": "2026-12-25T10:20:00Z" if ended else None,
            "created_at": "2026-12-25T10:00:00Z",
            "expires_at": "2026-12-26T10:00:00Z",
            "archived_at": None, "cancel_initiated_at": None,
            "results_url": (f"http://127.0.0.1:{PORT}/v1/messages/batches/{BID}/results"
                            if ended else None)}


def result(r):
    cid, p = r["custom_id"], r["params"]
    if cid == "q-2":
        return {"custom_id": cid, "result": {"type": "errored", "error": {
            "type": "error", "error": {"type": "api_error",
                                       "message": "Internal server error (stub)"}}}}
    q = p["messages"][-1]["content"]
    text = REPLIES.get(q, "(no example reply written)")
    msg = {"id": "msg_stub_" + cid, "type": "message", "role": "assistant",
           "model": p["model"], "content": [{"type": "text", "text": text}],
           "stop_reason": "end_turn", "stop_sequence": None,
           "usage": {"input_tokens": 40, "output_tokens": 9}}  # example values
    return {"custom_id": cid, "result": {"type": "succeeded", "message": msg}}


class H(BaseHTTPRequestHandler):
    def send(self, body, ctype="application/json"):
        data = body.encode()
        self.send_response(200)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        assert self.path == "/v1/messages/batches", self.path
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        STATE["requests"], STATE["checks"] = body["requests"], 0
        self.send(json.dumps(batch(False)))

    def do_GET(self):
        if self.path == f"/v1/messages/batches/{BID}":
            STATE["checks"] += 1
            self.send(json.dumps(batch(STATE["checks"] >= 2)))
        elif self.path == f"/v1/messages/batches/{BID}/results":
            rs = STATE["requests"]
            order = rs[-1:] + rs[:-1]  # last first: not the order sent
            self.send("".join(json.dumps(result(r)) + "\n" for r in order),
                      "application/binary")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), H).serve_forever()
