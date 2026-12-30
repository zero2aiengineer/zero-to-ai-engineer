"""The nightly backup job (cron or any scheduler): copy helper.db aside."""
import sys; sys.path[:0] = ["shared", "../shared"]
from shop import TODAY
from stores import nightly_backup
print("backup:", nightly_backup(TODAY))
