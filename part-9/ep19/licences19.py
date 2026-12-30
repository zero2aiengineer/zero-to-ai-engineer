"""List the licence tag of every model in the local Hugging Face cache (offline, local files only)."""
from huggingface_hub import scan_cache_dir
from huggingface_hub.repocard import metadata_load

for repo in sorted(scan_cache_dir().repos, key=lambda r: r.repo_id):
    if repo.repo_type != "model":
        continue
    snap = max(repo.revisions, key=lambda r: r.last_modified)   # newest snapshot
    card = snap.snapshot_path / "README.md"
    meta = metadata_load(card) if card.exists() else None
    tag = (meta or {}).get("license", "MISSING (no local card)")
    print(f"{repo.repo_id:40} {tag}")
