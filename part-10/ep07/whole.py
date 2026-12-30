"""The 'whole flow' card of See and Hear #7, run for real against the local stub."""
import base64, json, os, subprocess as sp, sys, urllib.request as ur
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.environ["SHARED"]); os.chdir(HERE)
from shop import get_order
from tts import update, speak, listen, length

URL = os.environ["STUB_URL"]
API = URL + "/v1/text:synthesize"           # local stub
h = {"content-type": "application/json"}

o = get_order("BK-1003")
text = update(o, say=True)          # words
speak(text, "order.aiff", voice="Daniel",
      rate=180)                     # voice, rate
_ = sp.run(["afconvert", "-f", "m4af", "-d",
     "aac", "order.aiff", "o.m4a"])  # format
first, done, n = listen(URL + "/stream")
req = {"input": {"text": text}, "voice": {"languageCode": "en-GB"},
       "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 16000}}
body = json.dumps(req).encode()
r = ur.urlopen(ur.Request(API, body, h))
reply = json.load(r)  # example reply
wav = base64.b64decode(reply["audioContent"])
print(text)
print("order.aiff", length("order.aiff"), "s; o.m4a", os.path.getsize("o.m4a"), "bytes")
print("stream: first", first, "s, done", done, "s,", n, "bytes")
print("reply wav", wav[:4], len(wav), "bytes")
