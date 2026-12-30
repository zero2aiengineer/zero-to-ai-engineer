"""Small sync helpers for the REPL. Each call starts the server as a
subprocess, speaks MCP to it over stdio, and shuts it down."""
import asyncio, json, sys
from mcp import Client, StdioServerParameters

def params(script="shop_server.py"):
    return StdioServerParameters(
        command=sys.executable, args=["-I", script])

async def _call(script, name, args):
    async with Client(params(script)) as c:
        return await c.call_tool(name, args)

async def _tools(script):
    async with Client(params(script)) as c:
        return (await c.list_tools()).tools

async def _resources(script):
    async with Client(params(script)) as c:
        return (await c.list_resources()).resources

async def _read(script, uri):
    async with Client(params(script)) as c:
        return (await c.read_resource(uri)).contents

def call(name, args, script="shop_server.py"): return asyncio.run(_call(script, name, args))
def tools(script="shop_server.py"): return asyncio.run(_tools(script))
def resources(script="shop_server.py"): return asyncio.run(_resources(script))
def read(uri, script="shop_server.py"): return asyncio.run(_read(script, uri))

def show(tool):
    """Print one tool as tools/list sends it (camelCase JSON)."""
    print(json.dumps(tool.model_dump(by_alias=True, exclude_none=True), indent=1))
