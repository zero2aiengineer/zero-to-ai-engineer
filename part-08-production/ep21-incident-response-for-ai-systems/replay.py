"""Replay each scene's REPL lines through code.InteractiveConsole against the
running helper and stub, and print exactly what Python shows."""
import code, io, sys, contextlib

PART = {
 "release": [
  'from client import *',
  'from prompts import reset, event',
  'reset()',
  'traffic(60)',
  'set_alias("v7", "release bot")',
  'ask("C001", "ebook")["reply"]',
 ],
 "alert": [
  'traffic(200, stop_on_alert=True)',
  'from incident import rows',
  'rows("events.jsonl")[-1]["event"]',
 ],
 "triage": [
  'from triage import severity, is_incident, SCALE',
  'is_incident(second_team=False,\n            customers_see_it=True,\n            unsolved_after_1h=False)',
  'severity(down=False, money_or_data=True,\n         customers_hit=4)',
 ],
 "mitigate": [
  'alert_ts = rows("events.jsonl")[-1]["ts"]',
  'set_alias("v6", "on-call")',
  'ask("C001", "ebook")["reply"]',
  'from incident import seconds',
  'fix_ts = rows("helper.log")[-1]["ts"]',
  'seconds(alert_ts, fix_ts)',
  'traffic(60)',
 ],
 "evidence": [
  'import hashlib, shutil',
  'shutil.copy("helper.log", "evidence.log")',
  'raw = open("evidence.log", "rb").read()',
  'hashlib.sha256(raw).hexdigest()[:12]',
 ],
 "affected": [
  'from incident import affected, SQL',
  'hit = affected()',
  'len(hit), sum(n for _, n in hit)',
  'hit[:4]',
 ],
 "message": [
  'from incident import message, bad_replies',
  'bad = bad_replies()',
  'print(message(bad[0]["ts"], bad[-1]["ts"]))',
 ],
 "timeline": [
  'from incident import timeline',
  'print("\\n".join(timeline()))',
  'moves = [e["ts"] for e in rows("events.jsonl")\n         if e["event"] == "alias"]',
  'seconds(moves[0], moves[1])',
  'len(rows("helper.log"))',
 ],
 "postmortem": [
  'from incident import postmortem, ACTIONS',
  'postmortem(hit)',
  'for a, t, who, bug in ACTIONS:\n    print(bug, f"{t:8}", a)',
 ],
}
con = code.InteractiveConsole({})
for name, lines in PART.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
