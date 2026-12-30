import sys; sys.path.insert(0, ".")
from try_server import *
try:
    print([t.name for t in tools("noisy_server.py")])
except Exception as e:
    print(type(e).__name__, str(e)[:300])
