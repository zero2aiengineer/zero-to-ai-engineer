"""The retention job: run once a day (from cron or any scheduler).
Deletes sampled payload rows older than 30 days. 30 is an example, not a rule."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logs import open_db, purge

if __name__ == "__main__":
    db = open_db()
    today = datetime.date.today().isoformat()
    print("deleted", purge(db, today, days=30), "rows")
