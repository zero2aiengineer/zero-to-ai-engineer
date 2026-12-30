"""Rebuild release/NOTICES.md with Safe AI #11's own code, for the release's
components only (the router's embedding model and the packages ep 11 checks).
Imports copyright11 from code/ep11 read-only (-B: no bytecode written there)."""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
CODE = pathlib.Path(os.environ.get("PART_CODE", HERE.parent))
sys.path.insert(0, str(CODE / "ep11-copyright-and-training-data"))
import copyright11 as cp
cp.MODELS = ["sentence-transformers/all-MiniLM-L6-v2"]
rows = cp.check_models() + cp.check_packages()
print(cp.write_notices(rows, HERE / "release" / "NOTICES.md"), "bytes")
