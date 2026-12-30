"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "call": ["from voice import *",
          "x, sr = load('customer.wav')",
          "sr, round(len(x) / sr, 2)  # rate, seconds"],
 "silence": ["text, reply, t = turn('customer.wav')",
             "t['first audio']  # seconds of silence"],
 "stt": ["str(stt.base_url)",
         "transcribe('customer.wav')"],
 "chain": ["text, reply, t = turn('customer.wav')",
           "shop.get_order('BK-1003')['status']",
           "reply[:44]"],
 "budget": ["for k, v in t.items():\n    print(f'{k:15} {v:5.2f}')"],
 "stream": ["first, parts = turn_streaming('customer.wav')",
            "parts[0][0], [s for _, s in parts]",
            "first  # seconds to first audio"],
 "compare": ["from statistics import median",
             "a = [turn('customer.wav')[2]['first audio']\n     for _ in range(5)]",
             "b = [turn_streaming('customer.wav')[0]\n     for _ in range(5)]",
             "a", "b", "median(a), median(b)"],
 "endturn": ["db = frames_db(*load('customer.wav'))",
             "len(db)  # 20 ms frames",
             "round(float(db.min())), round(float(db.max()))",
             "strip('customer.wav')  # 1 char = 0.2 s",
             "end_of_turn('customer.wav')"],
 "pause": ["end_of_turn('customer.wav', wait_ms=500)"],
 "bargein": ["b = barge_in(parts, 'stop.wav')",
             "b['stopped_at'], b['reply_secs']",
             "print(*b['heard'], sep='\\n')",
             "transcribe('stop.wav')"],
 "confirm": ["handle('refund.wav', 'unsure.wav')[0]",
             "handle('refund.wav', 'yes.wav')[0]"],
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
