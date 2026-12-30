# Code cards from RAG #12, run in this order by replay.py (not shown as REPL).
CARDS = {
 "api": '''docs = [{"type": "document", "title": i,
    "source": {"type": "text", "data": text[i],
               "media_type": "text/plain"},
    "citations": {"enabled": True}} for i in ids2]
content = docs + [{"type": "text", "text": q2}]
r = client.messages.create(model=MODEL,
    max_tokens=300,
    messages=[{"role": "user", "content": content}])''',
}
