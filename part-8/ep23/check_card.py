"""CI-style check: fail if card.md is older than the last prompt release,
or if its review date has passed. Exit code 1 means fail."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datetime, pathlib, re, sqlite3, sys

HERE = pathlib.Path(__file__).parent


def main(today=None):
    today = today or datetime.date.today().isoformat()
    card = (HERE / "card.md").read_text()
    made = re.search(r"^generated: (\S+)", card, re.M).group(1)
    review = re.search(r"review by: (\S+)", card).group(1)
    db = sqlite3.connect(HERE / "registry.db")
    new, at = db.execute(
        "SELECT new, at FROM moves WHERE name = 'help'"
        " AND alias = 'production' ORDER BY rowid DESC LIMIT 1").fetchone()
    if at > made:
        print(f"FAIL: card {made} is older than release help-v{new} {at}")
        return 1
    if today > review:
        print(f"FAIL: review date {review} has passed")
        return 1
    print(f"OK: card {made}, last release help-v{new} {at}")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
