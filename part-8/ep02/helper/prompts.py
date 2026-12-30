"""Prompts: every prompt the helper uses, with a version."""
VERSION = "help-v3"

SYSTEM = """You are Bookshop Helper.
Answer only from the help pages and tools.
If they do not answer it, say so.

Help pages:
{pages}"""


def system(pages):
    text = "\n".join(f"[{p['id']}] {p['text']}"
                     for p in pages)
    return SYSTEM.format(pages=text)
