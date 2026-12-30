"""Safe AI #9: the AI Act's application dates, generated from the texts.

Rows: (date, what, source, was). Sources: Art. 113 of Regulation (EU)
2024/1689 as amended by Art. 1(40) of Regulation (EU) 2026/1744, and
Art. 111(3)-(4) (111(4) added by 2026/1744). 'was' is the original date
where the amendment moved it. Read 2026-12-26. Education, not legal advice.
"""
from datetime import date, timedelta

PUBLISHED = date(2024, 7, 12)            # OJ L, 2024/1689, 12.7.2024
OMNIBUS_PUBLISHED = date(2026, 7, 24)    # OJ L, 2026/1744, 24.7.2026
# Art. 113: in force 'on the twentieth day following' publication.
IN_FORCE = PUBLISHED + timedelta(days=20)
# Reg. 2026/1744 Art. 4: in force 'on the third day following' it.
OMNIBUS_IN_FORCE = OMNIBUS_PUBLISHED + timedelta(days=3)

DATES = [
    (IN_FORCE, "Act in force", "Art. 113", None),
    (date(2025, 2, 2), "Art. 4 literacy, Art. 5 bans", "113(a)", None),
    (date(2025, 8, 2), "GPAI model rules (Ch. V)", "113(b)", None),
    (OMNIBUS_IN_FORCE, "Omnibus amendments in force", "2026/1744", None),
    (date(2026, 8, 2), "General date; Art. 50 duties", "Art. 113", None),
    (date(2026, 12, 2), "New bans: Art. 5(1)(ba),(bb)", "113(a)", None),
    (date(2026, 12, 2), "Art. 50(2): older gen. AI", "111(4)", None),
    (date(2027, 8, 2), "Older GPAI models comply", "111(3)", None),
    (date(2027, 12, 2), "High-risk, Annex III", "113(c)(i)",
     date(2026, 8, 2)),
    (date(2028, 8, 2), "High-risk, Annex I", "113(c)(ii)",
     date(2027, 8, 2)),
]


def timeline(today):
    for d, what, src, was in sorted(DATES, key=lambda r: r[0]):
        mark = "past" if d <= today else f"+{(d - today).days}d"
        print(f"{d} {mark:<6}{what}")


def moved():
    for d, what, src, was in DATES:
        if was:
            print(f"{what:<21}{was} → {d}")
