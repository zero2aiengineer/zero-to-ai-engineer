"""A local stand-in for the Messages API on 127.0.0.1:8816 (Agents #16).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape (text or tool_use blocks with a
stop_reason). Which agent is asking is read from the system prompt:
one agent, a lead agent (careful or vague), or a subagent. Its choices
are a fixed policy over the real tool results it is sent. Each reply
waits SIM_WAIT seconds: a made-up model latency, so timings mean
something. Usage token counts are example values, not real counts.
"""
import json, re, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SIM_WAIT = 0.3   # made-up model latency per reply, seconds
QUERY = {"international": "international delivery working days",
         "uk_standard": "uk delivery working days dispatch",
         "preorder": "pre-order charged dispatched release"}


def results(messages):
    out = []
    for m in messages:
        if m["role"] == "user" and isinstance(m["content"], list):
            out += [json.loads(b["content"]) for b in m["content"]
                    if b.get("type") == "tool_result"]
    return out


def use(*calls):
    return [{"type": "tool_use", "id": f"toolu_ep16_{i:02d}",
             "name": n, "input": a} for i, (n, a) in enumerate(calls)]


def text(t):
    return [{"type": "text", "text": t}]


def line(o):
    """One finding for one order, built from real tool results."""
    if o["status"] == "preorder":
        return f"{o['id']}: pre-order, out {o['release']}."
    if o["status"] == "dispatched":
        return f"{o['id']}: sent abroad {o['placed']}; may miss Christmas."
    return f"{o['id']}: not dispatched yet; will miss Christmas."


def check_orders(ids, seen):
    """Policy: per order, get_order, then check_stock, then search_help."""
    steps = []
    for oid in ids:
        steps.append(("get_order", {"order_id": oid}))
        o = next((s for s in seen if s.get("id") == oid), None)
        if o is None:
            break
        steps.append(("check_stock", {"title": o["items"][0]["title"].split(" (")[0]}))
        kind = "preorder" if o["status"] == "preorder" else o["shipping"]
        steps.append(("search_help", {"query": QUERY[kind]}))
    return steps


def worker(body, batch):
    """One agent or a subagent: one tool per step, then a summary."""
    task = body["messages"][0]["content"]
    seen = results(body["messages"])
    ids = list(dict.fromkeys(re.findall(r"BK-\d{4}", task)))
    lst = next((s for s in seen if isinstance(s, dict) and "open" in s), None)
    if not ids:
        if lst is None:
            return use(("list_open_orders", {}))
        ids = [o["id"] for o in lst["open"]]
        if "international" in task:
            ids = [o["id"] for o in lst["open"] if o["shipping"] == "international"]
        if "late" in task:
            ids = ids[:1]      # example reply: judges only BK-1003 "late"
    flat = [s for s in seen if isinstance(s, dict)] + \
           [p for s in seen if isinstance(s, list) for p in s]
    steps = check_orders(ids, flat)
    done = len(seen) - (1 if lst else 0)
    if batch and done < 3 * len(ids):     # one agent: a whole phase at once
        phase = done // len(ids)
        if done % len(ids) == 0:
            steps = [check_orders([i], flat)[phase] for i in ids]
            return use(*steps)
    elif done < len(steps):
        return use(steps[done])
    orders = [next(s for s in flat if s.get("id") == i) for i in ids]
    return text(" ".join(line(o) for o in orders))


BRIEF = ("Objective: check {id} for Christmas risk. Tools: get_order, "
         "check_stock, search_help. Output: one line with the id, the "
         "risk and what to tell the customer. Boundary: only {id}; do "
         "not check any other order.")


def lead(body):
    task = body["messages"][0]["content"]
    seen = results(body["messages"])
    vague = "one order per subagent" not in body["system"]
    if vague:
        if not seen:        # example reply: splits by theme, no list first
            return use(("delegate", {"brief": "Check the international orders."}),
                       ("delegate", {"brief": "Check the orders that might be late."}))
        return text("Christmas risk: " + " ".join(s["summary"] for s in seen))
    if not seen:
        return use(("list_open_orders", {}))
    if len(seen) == 1:
        return use(*[("delegate", {"brief": BRIEF.format(id=o["id"])})
                     for o in seen[0]["open"]])
    return text("Christmas risk: " + " ".join(s["summary"] for s in seen[1:]))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        sys_ = body.get("system", "")
        if sys_.startswith("You are the lead"):
            blocks = lead(body)
        else:
            blocks = worker(body, sys_.startswith("You are Bookshop Helper"))
        time.sleep(SIM_WAIT)
        stop = "tool_use" if blocks[0]["type"] == "tool_use" else "end_turn"
        out = {"id": "msg_stub16", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": 10, "output_tokens": 10}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8816), Handler).serve_forever()
