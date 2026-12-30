"""Fill the prompt registry with the help prompt's history (our own texts)."""
from registry import Registry

TEXTS = [
    ("Answer from the help pages only.", "first version"),
    ("Answer from the help pages only. Name the page you used.",
     "A/B winner, Production #16"),
    ("Answer from the help pages only. Name the page you used."
     " For returns, use returns-books.", "returns change, Production #17"),
    ("Answer from the help pages only. Name the page you used."
     " For returns, use returns-books, never archived pages.",
     "returns fix, 12/12 evals, Production #17"),
]


def seed(path="registry.db"):
    r = Registry(path)
    for i, (text, note) in enumerate(TEXTS, 1):
        r.register("help", f"[prompt help-v{i}] You are Bookshop Helper. " + text, note)
    r.set_alias("help", "production", len(TEXTS))
    return r
