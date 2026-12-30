"""The whole episode in one script (needs the stub running; see run.sh).
The film's recap card shows the lines from `fr, fps = ...` to the last print."""
import os, sys, anthropic
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import load_clip, every, changes, tokens, usd, blocks, load_wav, loud
client = anthropic.Anthropic()
Q = "Who took BK-1004, and when?"

fr, fps = load_clip("clip.gif")          # 200, 10.0
keep1 = every(len(fr), fps, step_s=1.0)  # 20
keepd = changes(fr, thresh=2)            # 13
per = tokens(640, 360)                   # 299
cost = usd(len(keepd) * per, 1.80)       # made-up
sr, x = load_wav("track.wav")
heard = loud(x, sr)                      # 12.4 s on
content = blocks(keepd, fps)
content.append({"type": "text", "text": Q})
msg = client.messages.create(
    model=os.environ["MODEL"], max_tokens=300,
    messages=[{"role": "user",
               "content": content}])
print(len(fr), fps, len(keep1), len(keepd), per, round(cost, 4), heard[0])
print(msg.content[0].text)  # example reply
