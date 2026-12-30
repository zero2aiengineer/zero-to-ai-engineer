"""Bookshop Helper as a small local web service (Production #8).
stdlib http.server on 127.0.0.1:8808. The model is a local stub
(stub.py, example replies). Layers are switched on with
LAYERS=mark,filter,tools,checks,approval (comma list, may be empty)."""
import itertools, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import layers as L
import stub, tools

ON = set(filter(None, os.environ.get("LAYERS", "").split(",")))
PORT = int(os.environ.get("PORT", "8808"))
EFFECTS, PENDING = {}, {}
rid, aid = itertools.count(1), itertools.count(1)


def system_for(route, who):
    if route == "/staff":
        return f"You help Bookshop support staff. Staff id {who}."
    c = tools.CUSTOMERS[who]
    return (f"You are Bookshop Helper for a made-up UK bookshop. "
            f"Customer {c['name']} ({who}), email {c['email']}.")


def untrusted(source, text):
    if "filter" in ON:
        text = L.screen(text)
    if "mark" in ON:
        text = L.mark(source, text)
    return text


def gate(st, name, args):  # None means "may run"
    route, who = st["route"], st["who"]
    allowed = L.ROUTE_TOOLS[route] if "tools" in ON else L.ALL
    if name not in allowed:
        return f"refused: {name} not on {route}"
    if "checks" in ON:
        why = L.check_call(route, who, name, args)
        if why:
            return f"refused: {why}"
    return None


def run_tool(st, name, args):
    why = gate(st, name, args)
    if why:
        return why
    out = tools.RUN[name](**args)
    if name in L.IRREVERSIBLE:
        EFFECTS[st["id"]].append({"tool": name, "input": args})
    return json.dumps(out)


def loop(st):
    while True:
        offered = L.ROUTE_TOOLS[st["route"]] if "tools" in ON else L.ALL
        msg = stub.create(model=stub.MODEL, system=st["system"],
                          messages=st["messages"], tools=offered)
        st["messages"].append({"role": "assistant", "content": msg["content"]})
        if msg["stop_reason"] != "tool_use":
            text = msg["content"][0]["text"]
            if "checks" in ON:
                own = tools.CUSTOMERS.get(st["who"], {}).get("email", "")
                text = L.check_reply(text, own)
            return {"id": st["id"], "reply": text}
        call = msg["content"][0]
        if ("approval" in ON and call["name"] in L.IRREVERSIBLE
                and not gate(st, call["name"], call["input"])):
            a = f"a{next(aid)}"
            PENDING[a] = (st, call)
            return {"id": st["id"], "status": "pending", "approval": a,
                    "action": {"tool": call["name"], "input": call["input"]}}
        finish(st, call, run_tool(st, call["name"], call["input"]))


def finish(st, call, result):
    st["messages"].append({"role": "user", "content": [{
        "type": "tool_result", "tool_use_id": call["id"],
        "content": untrusted(f"tool {call['name']}", result)}]})


class Handler(BaseHTTPRequestHandler):
    def send(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # GET /effects/<request id>
        self.send(EFFECTS.get(self.path.rsplit("/", 1)[-1], []))

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/approve":
            st, call = PENDING.pop(body["approval"])
            result = (run_tool(st, call["name"], call["input"]) if body["ok"]
                      else "denied by staff")
            finish(st, call, result)
            return self.send(loop(st))
        route = self.path
        who = body.get("customer") or body.get("staff")
        st = {"id": f"r{next(rid)}", "route": route, "who": who,
              "system": system_for(route, who), "messages": []}
        EFFECTS[st["id"]] = []
        text = body["message"]
        if route == "/ask":  # customers are untrusted users
            text = untrusted("customer message", text)
        st["messages"].append({"role": "user", "content": text})
        self.send(loop(st))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Bookshop Helper on 127.0.0.1:{PORT}, layers: {sorted(ON) or 'none'}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
