"""The local MCP server for capstone 3 (episode 8): 'bookshop-research', spoken to over stdio.

The agent starts this file as a subprocess and exchanges newline-delimited JSON-RPC on stdin/stdout
(MCP spec 2026-07-28, stdio transport). Built with the official MCP Python SDK (mcp 2.4.1, as in
Part 7, Agents #9). It serves the 7 tools with mcp: true in plan/tools.json and nothing else:
email_supplier is not served (least privilege). Each call is checked against the plan's JSON Schema
again here, so a bad call is refused even if a client forgets to check.
draft_reorder is served, but the CLIENT asks a person first; the annotations below are hints only
(the spec says clients must treat annotations as untrusted unless the server is trusted).
Reads only data/ and ../shared/help/. No network. Logs nothing to stdout (stdout is the JSON-RPC channel).
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # the project folder
from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from mcp.server.mcpserver.exceptions import ToolError
from research import tools as T

mcp = MCPServer("bookshop-research")
READ = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)


def run(name, args):
    """Validate against plan/tools.json, run the real function, return text (JSON for lists and dicts)."""
    args = {k: v for k, v in args.items() if v is not None}
    bad = T.validate(name, args)
    if bad:
        raise ToolError("; ".join(bad))           # the SDK turns this into isError: true
    out = T.FUNCS[name](**args)
    return out if isinstance(out, str) else json.dumps(out)


@mcp.tool(description=T.SPEC["sales_summary"]["description"], annotations=READ)
def sales_summary(month: str, group_by: str, genre: str | None = None) -> str:
    return run("sales_summary", dict(month=month, group_by=group_by, genre=genre))


@mcp.tool(description=T.SPEC["returns_summary"]["description"], annotations=READ)
def returns_summary(month: str, group_by: str, reason: str | None = None, genre: str | None = None,
                    late_after_days: int | None = None) -> str:
    return run("returns_summary", dict(month=month, group_by=group_by, reason=reason, genre=genre,
                                       late_after_days=late_after_days))


@mcp.tool(description=T.SPEC["catalogue_lookup"]["description"], annotations=READ)
def catalogue_lookup(title: str | None = None, genre: str | None = None, supplier: str | None = None) -> str:
    return run("catalogue_lookup", dict(title=title, genre=genre, supplier=supplier))


@mcp.tool(description=T.SPEC["search_invoices"]["description"], annotations=READ)
def search_invoices(query: str, supplier: str | None = None, k: int | None = None) -> str:
    return run("search_invoices", dict(query=query, supplier=supplier, k=k))


@mcp.tool(description=T.SPEC["read_invoice"]["description"], annotations=READ)
def read_invoice(invoice_id: str) -> str:
    return run("read_invoice", dict(invoice_id=invoice_id))


@mcp.tool(description=T.SPEC["search_help"]["description"], annotations=READ)
def search_help(query: str) -> str:
    return run("search_help", dict(query=query))


@mcp.tool(description=T.SPEC["draft_reorder"]["description"], annotations=WRITE)
def draft_reorder(isbn: str, copies: int) -> str:
    return run("draft_reorder", dict(isbn=isbn, copies=copies))


if __name__ == "__main__":
    mcp.run()   # stdio by default
