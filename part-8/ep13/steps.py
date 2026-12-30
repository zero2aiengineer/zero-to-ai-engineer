"""Time the two independent steps one after another, then together with
asyncio.gather (5 runs each). The steps' delays are made up; timings are
local, one machine."""
import asyncio, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MODEL", "placeholder-model-id")
os.environ.setdefault("SHARED", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
from service import retrieve, lookup

Q = "Where is BK-1003? Can I return physical books after delivery?"


async def seq():
    pages = await retrieve(Q, 2)
    order = await lookup("BK-1003")
    return pages, order


async def par():
    return await asyncio.gather(retrieve(Q, 2), lookup("BK-1003"))


async def main():
    for f in (seq, par):
        ts = []
        for _ in range(5):
            t0 = time.perf_counter(); pages, order = await f()
            ts.append(time.perf_counter() - t0)
        assert pages[0]["id"] == "returns-books" and order["status"] == "dispatched"
        print(f.__name__, [round(t, 3) for t in ts])

asyncio.run(main())
