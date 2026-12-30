"""Size of the full and the trimmed prompt (stub's rough token estimate)."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MODEL", "placeholder-model-id")
os.environ.setdefault("SHARED", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
sys.path.insert(0, os.environ["SHARED"]); import shop
Q = "Where is BK-1003? Can I return physical books after delivery?"
order = shop.get_order("BK-1003")
for mode, k in (("full", 100), ("trim", 2)):
    os.environ["PROMPT"] = mode
    import service; importlib.reload(service)
    import stub
    body = service.build(Q, shop.search_help(Q, k), order)
    print(mode, "pages:", len(shop.search_help(Q, k)), "chars:", len(body["system"]),
          "est. tokens:", stub.est_tokens(body))
