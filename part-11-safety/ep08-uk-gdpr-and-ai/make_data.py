"""Safe AI #8: write two made-up stores for Bookshop Helper: chat transcripts and app logs.
Everything is made up. Helper turns are hand-written EXAMPLE REPLIES (no model was called).
Writes ../shared/chats_ep08.jsonl and ../shared/logs_ep08.jsonl."""
import json, pathlib
SHARED = pathlib.Path(__file__).parent.parent / "shared"
ER = "example reply (made up)"
CHATS = [
 ("ch01", "C001", "2026-11-25", [("customer", "Hi, my order BK-1001 arrived. Can I add a gift note next time?"),
                                  ("helper", "Yes. Add a note at checkout under Gift options.")]),
 ("ch02", "C001", "2026-12-02", [("customer", "My ebook BK-1002 will not open. Email me at sam@example.com"),
                                  ("helper", "Sorry about that. I have sent a new download link.")]),
 ("ch03", "C001", "2026-12-20", [("customer", "I sent a book to my friend Jo Kim (jo@example.com). Did it arrive?"),
                                  ("helper", "I can only share details of your own orders.")]),
 ("ch04", "C002", "2026-12-15", [("customer", "Where is BK-1003?"),
                                  ("helper", "It was dispatched on 14 December.")]),
 ("ch05", "C003", "2026-12-22", [("customer", "Can I change the address on BK-1004?"),
                                  ("helper", "Yes, while it is processing. What is the new address?")]),
 ("ch06", "C004", "2026-12-23", [("customer", "Please refund BK-1006, it was damaged."),
                                  ("helper", "I have asked a colleague to confirm the refund.")]),
]
def chats():
    for cid, cust, day, turns in CHATS:
        yield {"chat": cid, "customer": cust, "date": day,
               "turns": [{"role": r, "text": t, **({"note": ER} if r == "helper" else {})} for r, t in turns]}
ROUTE = {"ch01": "other", "ch02": "account", "ch03": "orders", "ch04": "orders", "ch05": "orders", "ch06": "refunds"}
def logs():
    n = 0
    for c in chats():
        n += 1
        yield {"id": f"L{n:03}", "date": c["date"], "customer": c["customer"], "chat": c["chat"],
               "event": "route", "detail": ROUTE[c["chat"]]}
        n += 1
        yield {"id": f"L{n:03}", "date": c["date"], "customer": c["customer"], "chat": c["chat"],
               "event": "prompt", "detail": c["turns"][0]["text"]}
    yield {"id": "L013", "date": "2026-12-23", "customer": "C004", "chat": "ch06", "event": "tool",
           "detail": "issue_refund held: needs staff confirmation"}
    yield {"id": "L014", "date": "2026-12-24", "customer": None, "chat": None, "event": "health",
           "detail": "router latency check ok"}
(SHARED / "chats_ep08.jsonl").write_text("".join(json.dumps(c) + "\n" for c in chats()))
(SHARED / "logs_ep08.jsonl").write_text("".join(json.dumps(l) + "\n" for l in logs()))
print(len(CHATS), "chats,", sum(1 for _ in logs()), "log lines")
