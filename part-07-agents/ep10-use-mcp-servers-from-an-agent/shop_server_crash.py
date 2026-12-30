"""CRASH VARIANT: plain ValueError instead of ToolError.
A small MCP server for the made-up shop (Agents #10).

Runs over stdio: the agent starts it as a subprocess and speaks
JSON-RPC to it on stdin/stdout. Tools wrap the shared shop data.
All data is made up; prices are GBP (a UK shop).
"""
import pathlib, sys
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared"))
import shop  # the shared shop data and reference tools

mcp = MCPServer("shop")


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up an order by id, like BK-1001."""
    o = shop.get_order(order_id)
    if "error" in o:
        raise ValueError(o["error"])   # a crash: text stays here
    return o


@mcp.tool()
def search(title: str) -> dict:
    """Find a book in stock by its title."""
    s = shop.check_stock(title)
    if "error" in s:
        raise ToolError(s["error"])
    return s


if __name__ == "__main__":
    mcp.run()   # stdio is the default transport
