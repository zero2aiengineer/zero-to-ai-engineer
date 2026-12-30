"""Small sync helpers for the REPL lines in Capstone #8. Each one runs the project's real code:
a live MCP server over stdio, the local stub on 127.0.0.1 (example replies), the real agent loop.
Every server started here is stopped before the helper returns."""
import asyncio, json, os, pathlib, sys
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project3"
sys.path.insert(0, str(PROJECT))
from mcp import Client
from research.agent import server_params, LIMITS, system
from research.agent_eval import run_all, RESULTS
from research.evals import load_evalset
from research import stub, view

ROWS = {r["id"]: r for r in load_evalset()}


def served():
    """Start the MCP server, ask for its tools (tools/list), stop it."""
    async def go():
        async with Client(server_params()) as c:
            return [t.name for t in (await c.list_tools()).tools]
    return asyncio.run(go())


def call(name, args):
    """One tools/call on a fresh server: (isError, text)."""
    async def go():
        async with Client(server_params()) as c:
            r = await c.call_tool(name, args)
            return r.is_error, r.content[0].text
    return asyncio.run(go())


def first_reply(tid):
    """The stub's example reply to a task's first request (what a model would send back)."""
    body = {"model": "stub-model", "system": system(), "messages": [{"role": "user", "content": ROWS[tid]["q"]}]}
    blocks, stop = stub.reply(body)
    return stop, blocks


def ask(tid, fixes=True, person="yes", **limits):
    """Run one eval task through the real agent; spans go to a scratch file that is removed after."""
    def you(card):                       # a SIMULATED person: prints the card, gives the scripted answer
        print(card); print("> " + person)
        return person
    r = asyncio.run(run_all([ROWS[tid]], fixes=fixes, ask=you,
                            limits=dict(LIMITS, **limits), traces="demo_traces.jsonl"))[0]
    (RESULTS / "demo_traces.jsonl").unlink()
    r["tools"] = r["trace"].tools_called()
    r["kinds"] = [s["span"] for s in r["trace"].spans]
    return r


def scores(name="agent"):
    return json.loads((RESULTS / f"{name}.json").read_text())


def tree(tid):
    view.show(view.load(RESULTS / "agent_traces.jsonl"), tid)
