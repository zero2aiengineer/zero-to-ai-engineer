"""A tiny flag store for Bookshop Helper (Production #15).

Flags live in flags.json. on() reads the file on EVERY request, so a change
takes effect on the next request, with no deploy and no restart.
One machine only: with many servers you would keep flags in a database or a
distributed config store so every server sees the same change.
"""
import hashlib, json, os, pathlib

FILE = pathlib.Path(os.environ.get("FLAGS", "flags.json"))


def bucket(flag, cid):
    """A stable number from 0 to 99."""
    key = f"{flag}:{cid}".encode()
    h = hashlib.sha256(key).hexdigest()
    return int(h[:8], 16) % 100


def on(flag, cid):
    f = json.loads(FILE.read_text()).get(flag)
    if f is None or f["killed"]:
        return False          # unknown or killed: off
    if cid in f["allow"]:
        return True           # staff list
    return bucket(flag, cid) < f["percent"]


def set_flag(flag, **changes):
    """Change a flag: write a new file, then swap it in."""
    data = json.loads(FILE.read_text())
    data[flag].update(changes)
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    os.replace(tmp, FILE)  # swap in whole file
