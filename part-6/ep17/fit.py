"""Long context or retrieval? Small helpers for Bookshop Helper."""
from help import pages, search

everything = list(pages.values())  # all 20 pages, in file order


def per_day(tokens, questions=10_000, usd_per_m=1.80):
    """Input cost per day at a MADE-UP price (USD per million tokens)."""
    return round(tokens * questions * usd_per_m / 1_000_000, 2)


def position(page_id, docs):
    """Where a page sits in the prompt: 1 = first."""
    return [d["id"] for d in docs].index(page_id) + 1


def ranked(question):
    """All pages, best BM25 match first."""
    return [pages[i] for i, _ in search(question, k=len(pages))]


def for_customers(docs):
    """Drop staff-only and archived pages."""
    return [d for d in docs
            if d["audience"] == "public" and d.get("status") != "archived"]
