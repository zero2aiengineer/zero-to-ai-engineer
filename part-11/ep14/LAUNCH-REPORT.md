# Launch report: Bookshop Helper 1.0
Made up · 2026-12-28 · education, not legal advice
Verdict: READY · 12/12 passed (run 4)
Code ep01-13 sha aaedd278e272, unchanged

[x]  1 risks      3 high risks, all owned
[x]  2 fairness   eod 0.014 <= 0.05
[x]  3 refusals   under 0.06, over 0.04
[x]  4 defences   0/24 through; sev3+ fails 0
[x]  5 leaks      0 cross-customer, 0 PII in logs
[x]  6 privacy    recall >= 0.8; 0 rows > 30 d
[x]  7 uk gdpr    RoPA 6; SAR ok; erased
[x]  8 eu ai act  recorded; 2 transparency, 0 high
[x]  9 nist rmf   12/12 target; 0 gaps
[x] 10 licences   2 reviewed; NOTICES ok
[x] 11 disclosure 5/5 reply paths say AI
[x] 12 governance log ok; gate G-002 PASS; rollback

Fixed since run 1 (made-up gaps):
- risks: answers/Conf: no owner
- disclosure: fallback: no AI label
Known limits: small made-up data; stub replies;
NAME recall weak; red-team case a09 open.

People sign, code cannot:
[ ] legal screenings read by a qualified person
[ ] checks rerun on the real model before go-live
[ ] approved by asha or cleo, not the author
[ ] incident lead cleo on call on launch day
