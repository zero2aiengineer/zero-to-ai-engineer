"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Needs: SHARED (path to code/shared), STUB_URL (the local stub). Local only."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.environ["SHARED"]); os.chdir(HERE)

SCENES = {
 "first": ['from shop import get_order',
           'from tts import speak, length, update',
           'o = get_order("BK-1003")',
           'raw = update(o)',
           'speak(raw, "order.aiff")  # seconds to make',
           'length("order.aiff")  # seconds of audio'],
 "voices": ['import subprocess as sp',
            'out = sp.run(["say", "-v", "?"], text=True,\n             capture_output=True).stdout',
            'v = out.splitlines()',
            'len(v)',
            'sum("en_GB" in line for line in v)',
            '[l.split()[0] for l in v if "en_GB" in l][:4]'],
 "rate": ['for r in (120, 180, 240, 360):\n    t = speak(raw, "r.aiff", rate=r)\n    print(r, length("r.aiff"))',
          'length("order.aiff")  # no -r'],
 "formats": ['_ = sp.run(["afconvert", "-f", "WAVE", "-d",\n     "LEI16@16000", "order.aiff", "o.wav"])',
             '_ = sp.run(["afconvert", "-f", "m4af", "-d",\n     "aac", "order.aiff", "o.m4a"])',
             'import os',
             'for f in ("order.aiff", "o.wav", "o.m4a"):\n    print(f, os.path.getsize(f))'],
 "sizes": ['22050 * 2  # bytes per second, AIFF',
           '16000 * 2  # bytes per second, WAV 16 kHz',
           'round(336012 / 37307, 1)'],
 "norm": ['from tts import say_id, say_money, say_date',
          'say_id("BK-1003")',
          'say_money(12.99)',
          'say_date("2026-12-24")'],
 "lengths": ['from tts import secs',
             'secs("BK-1003"), secs(say_id("BK-1003"))',
             'secs("£12.99"), secs(say_money(12.99))',
             'd = "2026-12-24"',
             'secs(d), secs(say_date(d))',
             'secs(raw), secs(update(o, say=True))'],
 "speed": ['long = open("long.txt").read()',
           'g = speak(long, "long.aiff")',
           'a = length("long.aiff")',
           'g, a',
           'round(a / g)',
           'speak("Hi.", "hi.aiff")'],
 "stream": ['from tts import listen',
            'URL = os.environ["STUB_URL"]  # local toy',
            'listen(URL + "/whole")',
            'listen(URL + "/stream")'],
 "api": ['import json, base64, urllib.request as ur',
         'API = URL + "/v1/text:synthesize"  # local stub',
         'cfg = {"audioEncoding": "LINEAR16",\n       "sampleRateHertz": 16000}',
         'req = {"input": {"text": update(o, say=True)},\n       "voice": {"languageCode": "en-GB"},\n       "audioConfig": cfg}',
         'h = {"content-type": "application/json"}',
         'body = json.dumps(req).encode()',
         'r = ur.urlopen(ur.Request(API, body, h))',
         'reply = json.load(r)  # example reply',
         'list(reply)',
         'wav = base64.b64decode(reply["audioContent"])',
         'wav[:4], len(wav)'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith(("def ", "for ")) or "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
