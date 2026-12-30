"""One made-up month of Bookshop Helper media, priced with made-up prices."""
from cost import *
from notes import NOTES

# made-up monthly volumes
PHOTOS, INVOICES, NOTES_N, CLIPS = 900, 240, 600, 30
ASKS = 3          # questions the helper asks per voice note
REPLY = 150       # example output tokens per request

# real averages from our three say notes
NOTE_S = round(sum(seconds(f"note{i}.wav") for i in (1, 2, 3)) / 3, 2)
TEXT_TOK = round(sum(rough_text_tokens(t) for t in NOTES) / 3)

def voice(audio):
    if audio == "resend":        # audio in, every question
        return usd(NOTES_N * ASKS * NOTE_S * AUDIO_TOK_S)
    stt = NOTES_N * NOTE_S / 60 * PER_MIN   # transcribe once
    return stt + usd(NOTES_N * ASKS * TEXT_TOK)

def month(photo=(4032, 3024), tier=HIGH, inv_pages=4,
          audio="resend", fps=10, price=1.0):
    asks = PHOTOS + INVOICES + NOTES_N * ASKS + CLIPS
    lines = {
        "photos": usd(PHOTOS * photo_tokens(*photo, tier)),
        "pdfs": usd(INVOICES * pdf_tokens(inv_pages)),
        "voice": voice(audio),
        "video": usd(CLIPS * frame_tokens(20 * fps)),
        "replies": usd(asks * REPLY, OUT)}
    return {k: round(v * price, 2) for k, v in lines.items()}

def total(m):
    return round(sum(m.values()), 2)

LEVERS = dict(photo=(1008, 756), inv_pages=2,
              audio="transcript", fps=1)

def sensitivity():
    base = total(month())
    rows = [("base", {}), ("standard tier", dict(tier=STANDARD)),
            ("photos 1008px", dict(photo=(1008, 756))),
            ("2-page PDFs", dict(inv_pages=2)),
            ("transcripts", dict(audio="transcript")),
            ("1 fps video", dict(fps=1)),
            ("prices x2", dict(price=2)),
            ("prices x0.5", dict(price=0.5))]
    print(f"{'change':<14}{'USD':>7}{'vs base':>9}")
    for name, kw in rows:
        t = total(month(**kw))
        print(f"{name:<14}{t:>7.2f}{t / base - 1:>+9.0%}")
