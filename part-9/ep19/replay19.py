"""The >>> lines shown in the 'tags' scene, printed exactly."""
from huggingface_hub import scan_cache_dir
from huggingface_hub.repocard import metadata_load
repo = [r for r in scan_cache_dir().repos if r.repo_id.endswith("all-MiniLM-L6-v2")][0]
snap = max(repo.revisions, key=lambda r: r.last_modified)
card = snap.snapshot_path / "README.md"
meta = metadata_load(card)
for expr in ['meta["license"]', 'meta.get("license_name")', 'len(meta["datasets"])', 'meta["datasets"][2]']:
    print(">>> " + expr); v = eval(expr)
    if v is not None: print(repr(v))
