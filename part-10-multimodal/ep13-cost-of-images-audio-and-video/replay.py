"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "bill": ["from month import *",
          "month()  # made-up volumes and prices",
          "total(month())"],
 "where": ["photo_tokens(4032, 3024)  # one phone photo",
           "pdf_tokens(4)  # one 4-page invoice",
           "round(NOTE_S * AUDIO_TOK_S)  # one voice note",
           "frame_tokens(200)  # one 20 s clip, 10 fps"],
 "photo": ["image_tokens(4032, 3024)  # before any resize",
           "resized_size(4032, 3024, *STANDARD)",
           "photo_tokens(4032, 3024, STANDARD)",
           "resized_size(4032, 3024, *HIGH)",
           "photo_tokens(4032, 3024, HIGH)"],
 "resize": ["for side in (4032, 2016, 1008, 504):\n    im = shrink('photo.jpg', side)\n    print(im.size, photo_tokens(*im.size))",
            "round(1 - 972 / 4740, 2)"],
 "pdf": ["pages('invoice4.pdf')",
         "pdf_tokens(4), pdf_tokens(2)",
         "keep_pages('invoice4.pdf', 'inv2.pdf', 2)",
         "pages('inv2.pdf')"],
 "voice": ["[round(seconds(f'note{i}.wav'), 2) for i in (1, 2, 3)]",
           "NOTE_S",
           "mins = 600 * NOTE_S / 60  # made-up volume",
           "round(mins, 1), round(mins * PER_MIN, 2)"],
 "transcript": ["AUDIO_TOK_S * 60  # audio tokens a minute",
                "round(voice('resend'), 2)  # audio, 3 asks",
                "TEXT_TOK  # rough tokens, one transcript",
                "round(voice('transcript'), 2)  # once, then text"],
 "frames": ["image_tokens(640, 360)  # one frame",
            "frame_tokens(200), frame_tokens(20)",
            "image_tokens(320, 180)  # half-size frame",
            "round(usd(30 * frame_tokens(200)), 2)",
            "round(usd(30 * frame_tokens(20)), 2)"],
 "month": ["m = month()",
           "for k, v in m.items():\n    print(f'{k:<8} USD {v:6.2f}')",
           "total(m)"],
 "levers": ["l = month(**LEVERS)",
            "for k in m:\n    print(f'{k:<8} {m[k]:6.2f} -> {l[k]:6.2f}')",
            "total(l), round(1 - total(l) / total(m), 2)"],
 "sens": ["sensitivity()"],
 "batch": ["wait = m['pdfs'] + m['video']  # can wait",
           "round(total(m) - wait * 0.5, 2)",
           "round(total(l) - (l['pdfs'] + l['video']) * 0.5, 2)"],
 "cache": ["t = pdf_tokens(4)  # one invoice, 3 questions",
           "t * 3  # no cache",
           "round(t * (1.25 + 0.1 + 0.1))  # write, 2 reads",
           "round(26494 / 54816, 2)"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
