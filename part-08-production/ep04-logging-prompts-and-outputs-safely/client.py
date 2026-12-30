"""Talk to Bookshop Helper on 127.0.0.1:8802 with plain urllib."""
import json, urllib.request

def ask(customer, order, question):
    body = json.dumps({"customer": customer, "order": order,
                       "question": question}).encode()
    req = urllib.request.Request("http://127.0.0.1:8802/ask", body,
                                 {"content-type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())
