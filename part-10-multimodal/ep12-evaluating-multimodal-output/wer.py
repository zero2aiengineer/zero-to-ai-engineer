"""Word error rate on four voice notes, raw and normalised (See and Hear #12).

Transcripts come from the local stub (hand-written example transcripts with
planted mishearings); jiwer scores them against what we told `say` to speak.
"""
import os, re
import jiwer, requests

SAID = {"v1.wav": "Hi, order BK-1004 arrived with a torn cover.",
        "v2.wav": "Please cancel order BK-1107, I bought it twice.",
        "v3.wav": "The receipt for Night Trains shows the wrong total.",
        "v4.wav": "Can I collect order BK-1112 from the York shop on Friday?"}


def transcribe(path):
    r = requests.post(os.environ["STT_URL"],
        headers={"Authorization": "Bearer " + os.environ["STT_API_KEY"]},
        files={"file": (os.path.basename(path), open(path, "rb"), "audio/wav")},
        data={"model": os.environ["MODEL"]})
    return r.json()["text"]


def norm(s):
    return re.sub(r"[^\w\s-]", "", s.lower())       # lower case, drop punctuation, keep BK-1004


if __name__ == "__main__":
    for name, ref in SAID.items():
        hyp = transcribe("voice/" + name)
        print(name, repr(hyp), "# example transcript")
        print("   WER raw", round(jiwer.wer(ref, hyp), 3), " normalised", round(jiwer.wer(norm(ref), norm(hyp)), 3))
    refs = [norm(r) for r in SAID.values()]
    hyps = [norm(transcribe("voice/" + n)) for n in SAID]
    print("all four, normalised:", round(jiwer.wer(refs, hyps), 3))
    o = jiwer.process_words(norm(SAID["v2.wav"]), norm(transcribe("voice/v2.wav")))
    print("v2:", o.substitutions, "substitution(s) of", len(norm(SAID["v2.wav"]).split()), "words")
