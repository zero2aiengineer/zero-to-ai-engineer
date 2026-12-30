"""A tiny MCP server for the made-up bookshop (Agents #8)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "shared"))
import shop
from mcp.server import MCPServer

mcp = MCPServer("bookshop")

@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one order by id, e.g. BK-1005."""
    return shop.get_order(order_id)

@mcp.tool()
def check_stock(title: str) -> dict:
    """How many copies of a book are in stock."""
    return shop.check_stock(title)

@mcp.resource("help://{page}")
def help_page(page: str) -> str:
    """One help page as text."""
    return (shop.HERE / "help" / f"{page}.md").read_text()

@mcp.prompt()
def damaged_reply(order_id: str) -> str:
    """Draft a reply about a damaged book."""
    return f"Order {order_id} arrived damaged. Check it, then draft a kind reply."

if __name__ == "__main__":
    mcp.run()  # stdio by default
