"""What licence evidence sits in each cached snapshot? (local files only)"""
from huggingface_hub import scan_cache_dir
from huggingface_hub.repocard import metadata_load
for repo in sorted(scan_cache_dir().repos, key=lambda r: r.repo_id):
    snap = max(repo.revisions, key=lambda r: r.last_modified)
    names = sorted(p.name for p in snap.snapshot_path.iterdir())
    lic = [n for n in names if n.upper().startswith(("LICEN", "NOTICE"))]
    card = snap.snapshot_path / "README.md"
    meta = metadata_load(card) if card.exists() else {}
    print(repo.repo_id, "| card:", card.exists(), "| LICENSE/NOTICE files:", lic or "none",
          "| datasets tag:", len(meta.get("datasets") or []), "| base_model:", meta.get("base_model"))
