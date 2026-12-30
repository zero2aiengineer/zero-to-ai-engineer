"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)

SCENES = {
 "samples": ['import os, wave, numpy as np',
             'w = wave.open("voice.wav")',
             'w.getframerate(), w.getnchannels()',
             'raw = w.readframes(w.getnframes())',
             'x = np.frombuffer(raw, dtype=np.int16)',
             'sr = w.getframerate()',
             'len(x), len(x) / sr',
             'x[16000:16004]',
             'len(raw), os.path.getsize("voice.wav")'],
 "wave": ['int(x.max()), int(x.min())',
          'quiet = np.abs(x) < 100',
          'round(float(quiet.mean()), 2)'],
 "frames": ['win, hop = int(0.025 * sr), int(0.010 * sr)',
            'win, hop',
            '1 + (len(x) - win) // hop',
            'from lab import frames',
            'F = frames(x, sr)  # 25 ms, 10 ms hop',
            'F.shape'],
 "spectro": ['from lab import logmel',
             'S = logmel(x, sr)  # numpy, in lab.py',
             'S.shape',
             'S.size, F.size'],
 "whisper": ['from stt import PROC  # whisper-tiny\'s',
             'fe = PROC.feature_extractor',
             'fe.sampling_rate, fe.n_fft, fe.hop_length',
             'f = fe(x / 32768, sampling_rate=sr)',
             'f.input_features[0].shape'],
 "request": ['import time; from stt import transcribe',
             't = time.perf_counter()',
             'text = transcribe("voice.wav"); text',
             'round(time.perf_counter() - t, 2)  # seconds'],
 "mishear": ['from lab import add_noise, save',
             'noisy = add_noise(x, snr_db=5)',
             'save("voice_noisy.wav", sr, noisy)',
             'bad = transcribe("voice_noisy.wav"); bad'],
 "wer": ['import jiwer',
         'from lab import norm  # lower case, no commas',
         'ref = norm("Hi, where is order BK-1003?"); ref',
         'norm(text)',
         'jiwer.wer(ref, norm(text))',
         'r = jiwer.process_words(ref, norm(text))',
         'r.substitutions, r.insertions, r.deletions',
         'jiwer.wer(ref, norm(bad))'],
 "catch": ['import json, re',
           'rows = json.load(open("orders.json"))',
           'orders = {o["id"]: o for o in rows}',
           'pat = r"BK-?\\d{4}\\b"  # hyphen optional',
           'oid = re.search(pat, text)[0]; oid',
           'oid in orders',
           're.search(pat, bad)[0] in orders',
           'c = "C002"  # who sent it',
           '[o["id"] for o in rows if o["customer"] == c]'],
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
