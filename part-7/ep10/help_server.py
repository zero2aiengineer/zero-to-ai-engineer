"""A second MCP server: the shop's help pages (Agents #10).

It also has a tool called `search`, like the shop server, so an
agent that uses both must tell the two apart.
"""
import pathlib, sys
from mcp.server import MCPServer

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared"))
import shop

mcp = MCPServer("help")


@mcp.tool()
def search(query: str) -> list:
    """Search the help pages; returns the best page."""
    return [{"id": p["id"], "title": p["title"]}
            for p in shop.search_help(query, k=1)]


if __name__ == "__main__":
    mcp.run()
