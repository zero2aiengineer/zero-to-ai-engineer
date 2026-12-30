"""A tiny prompt registry in one sqlite file: numbered versions that never
change, aliases that point at one version, a log of every alias move."""
import sqlite3, difflib, datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS versions (
  name TEXT, version INT, text TEXT,
  note TEXT, at TEXT, PRIMARY KEY (name, version));
CREATE TABLE IF NOT EXISTS aliases (
  name TEXT, alias TEXT, version INT,
  PRIMARY KEY (name, alias));
CREATE TABLE IF NOT EXISTS moves (
  name TEXT, alias TEXT, old INT, new INT, at TEXT);
CREATE TRIGGER IF NOT EXISTS read_only
BEFORE UPDATE ON versions
BEGIN SELECT RAISE(ABORT,
  'versions are read-only'); END;
"""


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


class Registry:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.executescript(SCHEMA)

    def register(self, name, text, note):
        n = self.db.execute(
            "SELECT COALESCE(MAX(version), 0) + 1 FROM versions"
            " WHERE name = ?", (name,)).fetchone()[0]
        self.db.execute("INSERT INTO versions VALUES (?, ?, ?, ?, ?)",
                        (name, n, text, note, now()))
        return n

    def text(self, name, version):
        return self.db.execute(
            "SELECT text FROM versions WHERE name = ? AND version = ?",
            (name, version)).fetchone()[0]

    def versions(self, name):
        return self.db.execute(
            "SELECT version, note FROM versions WHERE name = ?"
            " ORDER BY version", (name,)).fetchall()

    def version_of(self, name, alias):
        row = self.db.execute(
            "SELECT version FROM aliases WHERE name = ? AND alias = ?",
            (name, alias)).fetchone()
        return row and row[0]

    def get(self, name, alias):
        v = self.version_of(name, alias)
        return v, self.text(name, v)

    def set_alias(self, name, alias, version):
        old = self.version_of(name, alias)
        self.db.execute("INSERT OR REPLACE INTO aliases VALUES (?, ?, ?)",
                        (name, alias, version))
        self.db.execute("INSERT INTO moves VALUES (?, ?, ?, ?, ?)",
                        (name, alias, old, version, now()))

    def moves(self, name, alias):
        return self.db.execute(
            "SELECT old, new FROM moves WHERE name = ? AND alias = ?",
            (name, alias)).fetchall()

    def diff(self, name, a, b):
        old = self.text(name, a).splitlines()
        new = self.text(name, b).splitlines()
        return list(difflib.unified_diff(
            old, new, f"v{a}", f"v{b}",
            lineterm="", n=0))
