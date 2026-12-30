"""Licence checklist: flag any model whose licence tag is missing or not on our allowlist.
Example policy for a made-up shop. Not legal advice: a flag means a person reads the licence."""
import sys, pathlib
from huggingface_hub import scan_cache_dir
from huggingface_hub.repocard import metadata_load

ALLOW = {"apache-2.0", "mit"}          # our example allowlist
CARDS = pathlib.Path("cards")          # cards saved by hand from the Hub

def cards():
    for repo in scan_cache_dir().repos:
        if repo.repo_type == "model":
            snap = max(repo.revisions, key=lambda r: r.last_modified)
            yield repo.repo_id, snap.snapshot_path / "README.md", "cache"
    if "--saved" in sys.argv:
        for f in CARDS.glob("*.md"):
            yield f.stem.replace("__", "/"), f, "saved"

seen, flags = {}, 0
for rid, path, where in cards():
    if path.exists():
        seen[rid] = (metadata_load(path) or {}, where)
    else:
        seen.setdefault(rid, ({}, where))
for rid in sorted(seen):
    meta, where = seen[rid]
    tag, data = meta.get("license"), meta.get("datasets") or []
    if tag is None:
        flag, why = True, "no licence tag"
    elif tag not in ALLOW:
        flag, why = True, f"{tag}: not on list"
    else:
        flag, why = False, tag + (f" + {len(data)} dataset" + "s" * (len(data) > 1) if data else "")
    flags += flag
    print(f"{'FLAG' if flag else 'ok':5}{rid.split('/')[1]:23}{why}")
print(f"{flags} flagged of {len(seen)}")
sys.exit(1 if flags else 0)
