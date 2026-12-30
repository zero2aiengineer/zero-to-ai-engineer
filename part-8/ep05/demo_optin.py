"""Run one request in a fresh process and show what content the chat span holds."""
from helper import *
serve(8856)
post("Where is BK-1004?", "C003", port=8856)
chat1 = memory.get_finished_spans()[0]
print(CAPTURE)
m = chat1.attributes.get("gen_ai.input.messages")
print(m and (m[0]["role"], m[0]["parts"][0]["content"]))
