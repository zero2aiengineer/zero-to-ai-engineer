"""Bookshop Helper's MCP server: three shop tools and one resource, over stdio.
All shop data is made up (prices in GBP). Never print() here: stdout carries MCP messages."""
import pathlib, sys
from typing import Annotated
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import (
    ToolError)

SHARED = pathlib.Path(__file__).parent / "shared"
if not SHARED.exists():                      # code/ep09 sits beside code/shared
    SHARED = pathlib.Path(__file__).parent.parent / "shared"
sys.path.insert(0, str(SHARED))
import shop  # the Part 7 reference tools over made-up shop data

mcp = MCPServer("bookshop")
print("bookshop server starting")  # wrong: stdout is for MCP messages


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one order, e.g. BK-1001."""
    order = shop.get_order(order_id)
    if "error" in order:
        raise ToolError(order["error"])
    return order


@mcp.tool()
def check_stock(title: str) -> dict:
    """Copies of a book in stock."""
    book = shop.check_stock(title)
    if "error" in book:
        raise ToolError(book["error"])
    return book


@mcp.tool()
def search_help(
    query: str,
    k: Annotated[int, Field(ge=1, le=5)] = 2,
) -> list:
    """Search the public help pages."""
    return shop.search_help(query, k)


@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """The shop's returns page, as text."""
    page = SHARED / "help" / "returns-books.md"
    return page.read_text()


if __name__ == "__main__":
    mcp.run()  # no argument: stdio
