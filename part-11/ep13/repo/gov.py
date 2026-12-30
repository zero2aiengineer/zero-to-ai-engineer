"""Load governance.toml and the files it watches. Standard library only."""
import hashlib, json, pathlib, subprocess, tomllib
HERE = pathlib.Path(__file__).parent
cfg = tomllib.loads((HERE / "governance.toml").read_text())

def who(duty):
    return cfg["duties"][duty]

def may_approve(name, author):
    return name in who("approves_a_release") and name != author

def prompt_sha():
    raw = (HERE / cfg["watched"]["prompt"]).read_bytes()
    return hashlib.sha256(raw).hexdigest()[:10]

def model():
    for line in (HERE / cfg["watched"]["model"]).read_text().splitlines():
        if line.startswith("MODEL="):
            return line.split("=", 1)[1].strip()

def current():
    return {"prompt": prompt_sha(), "model": model()}

def changes():
    p = HERE / "changes.jsonl"
    if not p.exists(): return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]

def gate_record(gid):
    p = HERE / "gates" / f"{gid}.json"
    return json.loads(p.read_text()) if p.exists() else None

def gates():
    return [json.loads(p.read_text()) for p in sorted((HERE / "gates").glob("G-*.json"))]

def author():
    r = subprocess.run(["git", "config", "user.name"], cwd=HERE, capture_output=True, text=True)
    return r.stdout.strip() or "unknown"
