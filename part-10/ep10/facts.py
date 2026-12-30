"""Real CLIP facts shown in subtitles: parameter counts, sizes, timing (local, one machine), extra checks."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
t0 = time.perf_counter()
import realclip as clip
print("load + draw seconds", round(time.perf_counter() - t0, 1))
import torch
m = clip.model
print("parameters", sum(p.numel() for p in m.parameters()))
print("image encoder", sum(p.numel() for p in m.vision_model.parameters()) + m.visual_projection.weight.numel())
print("text encoder", sum(p.numel() for p in m.text_model.parameters()) + m.text_projection.weight.numel())
print("pixel_values", tuple(clip.proc(images=clip.images[:1], return_tensors="pt")["pixel_values"].shape))
print("embedding", tuple(clip.embed_images(clip.images[:1]).shape), tuple(clip.embed_texts(["a"]).shape))
clip.embed_images(clip.images[:4])  # warm-up
t = time.perf_counter(); clip.embed_images(clip.images); s = time.perf_counter() - t
print("200 drawings seconds", round(s, 1), "one CPU thread")
print("logit scale", round(m.logit_scale.exp().item(), 2))
S = clip.similarity([7, 5, 12, 1, 0]); print("similarity", [[round(v, 2) for v in r] for r in S.tolist()])
print("kind confusion", clip.confusion(clip.KIND, "kind"))
mix = clip.make(160, 0, seed=14, counts=(1, 2, 3, 4))
print("count 1-4 confusion", clip.confusion(clip.CNT, "count", mix, clip.BOOK))
print("torn picks", clip.picks(clip.TORN))
top = clip.search("a red book with a torn corner", 10)
print("top 10", top)
print("top 10 red", sum(clip.attrs[i]["colour"] == "red" for i, _ in top), "torn", sum(clip.attrs[i]["torn"] for i, _ in top))
print("red and torn in held-out set", sum(a["kind"] == "book" and a["colour"] == "red" and a["torn"] for a in clip.attrs))
print("six titles 14 px", clip.zero_shot(clip.SIX, "title", clip.six14))
print("photo-of template:")
P = lambda d: {k: ("a photo of " + v if isinstance(v, str) else ["a photo of " + x for x in v]) for k, v in d.items()}
print(" colour", clip.zero_shot(P(clip.COL), "colour"), "torn", clip.zero_shot(P(clip.TORN), "torn"),
      "kind", clip.zero_shot(P(clip.KIND), "kind", kinds=clip.ALL), "count", clip.zero_shot(P(clip.CNT3), "count"))
import transformers; print("torch", torch.__version__, "transformers", transformers.__version__)
