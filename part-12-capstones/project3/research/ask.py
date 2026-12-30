"""python -m research.ask "question": run the research agent once, from a terminal or a container.

RESEARCH_STUB=1 (the default when no key is set): the model's replies come from the local stub with
the generic planner (example replies), on 127.0.0.1. No key, no cost, no network.
RESEARCH_STUB=0: the real anthropic client reads ANTHROPIC_API_KEY and MODEL from the environment
(keys live in environment variables, never in code; pick a current model ID from the provider's
models page). The course never runs this mode: it would call a paid API.
A person answers yes/no in the terminal before any draft reorder. Spans go to results/ask_traces.jsonl,
one JSON log line per task to stderr.
"""
import asyncio, logging, os, sys
import anthropic
from mcp import Client
from .data import PROJECT
from .agent import solve, server_params, TOOLS, PRICE
from .otel import AgentTrace, setup
from . import logs, planner, stub


def person(card):
    print(card, flush=True)
    return input("> ").strip()


async def main(question):
    use_stub = os.environ.get("RESEARCH_STUB", "1" if not os.environ.get("ANTHROPIC_API_KEY") else "0") == "1"
    srv = None
    if use_stub:
        srv, url = stub.start(planner.reply)
        llm = anthropic.AsyncAnthropic(base_url=url, api_key="placeholder-not-a-key", max_retries=0)
    else:
        llm = anthropic.AsyncAnthropic(max_retries=2)            # reads ANTHROPIC_API_KEY from the environment
    h = logging.StreamHandler(sys.stderr); h.setFormatter(logs.JsonLines())
    logs.log.handlers[:] = [h]; logs.log.setLevel(logging.INFO); logs.log.propagate = False
    provider, tracer = setup(PROJECT / "results" / "ask_traces.jsonl")
    try:
        async with Client(server_params()) as mcp:
            assert [t.name for t in (await mcp.list_tools()).tools] == [t["name"] for t in TOOLS]
            t = AgentTrace("ask", tracer)
            with t.span("task", q=question) as root:
                text = await solve(question, t, llm, mcp, person)
                root["answer"] = text
            calls = [s for s in t.spans if s["span"] == "model_call"]
            tin, tout = sum(s["input_tokens"] for s in calls), sum(s["output_tokens"] for s in calls)
            logs.task("ask", question, root.get("stop"), len(t.tools_called()), tin, tout,
                      round((tin * PRICE["input"] + tout * PRICE["output"]) / 1e6, 5), root["ms"])   # made-up prices
            print(text)
    finally:
        provider.shutdown()
        if srv:
            srv.shutdown()


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Which science books are out of stock right now?"))
