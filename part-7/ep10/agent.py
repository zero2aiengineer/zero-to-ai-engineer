"""Bookshop Helper, Agents #10: use MCP servers from an agent.

The agent is an MCP host: it starts each MCP server over stdio with
the official `mcp` Python SDK, asks it for its tools (tools/list),
turns them into Messages API tool definitions, runs the agent loop,
and sends every tool_use to the right server (tools/call).
The model's side is a local stub (stub.py), never a paid API: run.sh
sets ANTHROPIC_BASE_URL to http://127.0.0.1:8810 and a placeholder
key. MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
from contextlib import AsyncExitStack
import anthropic
from mcp import Client, StdioServerParameters

HERE = pathlib.Path(__file__).parent
MODEL = os.environ["MODEL"]       # your model ID
llm = anthropic.AsyncAnthropic()  # key from env
MAX_STEPS = 6
NAME = r"^[a-zA-Z0-9_-]{1,128}$"  # Messages API tool name rule


def server(file):
    """How to start one MCP server: a command, run as a subprocess."""
    return StdioServerParameters(command=sys.executable,
                                 args=["-I", str(HERE / file)])


SHOP = server("shop_server.py")
HELP = server("help_server.py")
CRASH = server("shop_server_crash.py")   # raises plain ValueError
ONE = {"shop": SHOP}
BOTH = {"shop": SHOP, "help": HELP}      # our own labels

# Episode 3 style: a tool list typed by hand (now out of date)
HAND_TOOLS = [
    {"name": "get_order", "description": "Look up an order.",
     "input_schema": {"type": "object",
                      "properties": {"order_id": {"type": "string"}},
                      "required": ["order_id"]}},
    {"name": "check_stock", "description": "Check stock by title.",
     "input_schema": {"type": "object",
                      "properties": {"title": {"type": "string"}},
                      "required": ["title"]}},
]


async def once(params, name, args):
    """Start a server, make one tools/call, stop it."""
    async with Client(params) as c:
        return await c.call_tool(name, args)


def to_claude(t, prefix=""):
    """MCP tool (from tools/list) -> Messages API tool definition."""
    return {"name": prefix + t.name,
            "description": t.description or "",
            "input_schema": t.input_schema}


def to_result(b, out):
    """MCP CallToolResult -> Messages API tool_result block."""
    text = "\n".join(x.text for x in out.content if x.type == "text")
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": text, "is_error": out.is_error}


async def connect(stack, servers, prefix=False):
    """Start every server, list its tools, build tools + routes."""
    tools, route = [], {}
    for key, params in servers.items():
        c = await stack.enter_async_context(Client(params))
        pre = key + "_" if prefix else ""
        for t in (await c.list_tools()).tools:
            tools.append(to_claude(t, pre))
            route[pre + t.name] = (key, c, t.name)
    return tools, route


def msg(role, content):
    return {"role": role, "content": content}


async def ask(msgs, tools):
    """One model call (here: the local stub) with the MCP tools."""
    return await llm.messages.create(model=MODEL, max_tokens=1024,
                                     tools=tools, messages=msgs)


async def run_tools(r, route, step):
    """Send every tool_use to its server (tools/call)."""
    results = []
    for b in r.content:
        if b.type == "tool_use":
            key, c, name = route[b.name]
            out = await c.call_tool(name, b.input)
            print(f"step {step}: {b.name} → {key}/{name},"
                  f" isError={out.is_error}")
            results.append(to_result(b, out))
    return results


async def agent(q, servers, prefix=False):
    async with AsyncExitStack() as st:
        tools, route = await connect(st, servers, prefix)
        msgs = [msg("user", q)]
        for step in range(1, MAX_STEPS + 1):
            r = await ask(msgs, tools)
            if r.stop_reason != "tool_use":
                return r.content[-1].text
            results = await run_tools(r, route, step)
            msgs += [msg("assistant", r.content),
                     msg("user", results)]
        return f"Stopped after {MAX_STEPS} steps."
