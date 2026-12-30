"""Tools: the actions the model may ask for."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "shared"))
import shop
import logs

SCHEMAS = [
    {"name": "get_order",
     "description": "Look up one of this customer's orders by id, e.g. BK-1001.",
     "input_schema": {"type": "object",
                      "properties": {"order_id": {"type": "string"}},
                      "required": ["order_id"]}},
    {"name": "check_stock",
     "description": "How many copies of a book are in stock.",
     "input_schema": {"type": "object",
                      "properties": {"title": {"type": "string"}},
                      "required": ["title"]}},
]


def run(name, args, customer):
    if name == "get_order":
        o = shop.get_order(args["order_id"])
        if o.get("customer") not in (None, customer):
            return {"error": "Not your order."}
        return o
    if name == "check_stock":
        return shop.check_stock(args["title"])
    return {"error": f"Unknown tool {name}."}


def run_all(reply, customer):
    """Run every tool the model asked for; return the two new messages."""
    results = []
    for b in reply.content:
        if b.type == "tool_use":
            with logs.span("tools", b.name):
                out = run(b.name, b.input, customer)
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": json.dumps(out)})
    said = [b.model_dump(exclude_none=True) for b in reply.content]
    return [{"role": "assistant", "content": said},
            {"role": "user", "content": results}]
