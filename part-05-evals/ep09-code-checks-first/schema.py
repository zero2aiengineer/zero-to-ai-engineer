SCHEMA = {
  "type": "object",
  "required": ["order_id", "items", "subtotal_gbp"],
  "properties": {
    "order_id": {"type": "string"},
    "items": {"type": "array", "items": {
      "type": "object",
      "required": ["title", "qty", "price_gbp"],
      "properties": {
        "title": {"type": "string"},
        "qty": {"type": "integer", "minimum": 1},
        "price_gbp": {"type": "number"}}}},
    "subtotal_gbp": {"type": "number"}}}
