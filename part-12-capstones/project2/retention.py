"""Retention (Capstone #6): delete what we no longer need, on a schedule. Part 8 #20, Part 11 #7.

The periods below are MADE UP for the demo. Choose real ones with whoever owns your records; the extracted
fields are accounting records with their own legal keeping duties, which this code does not decide.
UK GDPR Art. 5(1)(e), storage limitation: personal data kept no longer than necessary. Education, not legal advice.
"""
import pathlib, time

POLICY_DAYS = {"source PDFs": 30, "review queue": 30, "logs": 90}   # made up


def purge(folder, days, now=None, pattern="*"):
    """Delete files in folder older than `days` (by modification time). Returns the names deleted."""
    now = time.time() if now is None else now
    gone = []
    for p in sorted(pathlib.Path(folder).glob(pattern)):
        if p.is_file() and now - p.stat().st_mtime > days * 86400:
            p.unlink()
            gone.append(p.name)
    return gone
