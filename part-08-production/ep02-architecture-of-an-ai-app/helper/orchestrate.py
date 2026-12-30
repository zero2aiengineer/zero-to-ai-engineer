"""Orchestration: decides the steps for one question."""
import logs, model_client, prompts, retrieval, storage, tools

TOOLS = tools.SCHEMAS


def handle(rid, customer, question):
    with logs.span("retrieval", "search_help"):
        pages = retrieval.search(question)
    system = prompts.system(pages)
    msgs = [{"role": "user", "content": question}]
    for calls in range(1, 4):
        with logs.span("model", f"call {calls}"):
            out = model_client.ask(system, msgs, TOOLS)
        if out.stop_reason != "tool_use":
            break
        msgs += tools.run_all(out, customer)
    text = out.content[0].text
    with logs.span("storage", "save"):
        storage.save(rid, customer, question, text,
                     prompts.VERSION, calls)
    return {"rid": rid, "reply": text}
