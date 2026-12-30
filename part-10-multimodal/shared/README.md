# Shared made-up data for Part 10 (Models That See and Hear)

Copied from Part 9: help/ (20 pages), customers.json, orders.json, stock.json, shop.py (made-up shop, GBP prices,
TODAY = 2026-12-24).

Media: make every image and sound yourself with code (Pillow drawings of receipts, invoices, order slips, charts,
book covers; macOS `say` + `afconvert` for speech). Never use photos or audio from the internet. Keep generated
media under code/epNN/ and small (< 200 KB each); keep the generator script so anyone can rebuild it.

Tools already on this machine (offline, free):
- tesseract (Homebrew) — classic OCR
- Apple Vision text recognition via `swift` (VNRecognizeTextRequest on an image file; no permission prompt for files)
- macOS `say` (text to speech) and `afconvert` (audio formats)
- Python packages via uv (Pillow, numpy, scipy, matplotlib, etc.)
- Cached HF models: all-MiniLM-L6-v2 and others from Part 9 (text only). No vision or speech models are cached.

Not available without a download the user has not approved: CLIP / SigLIP, Whisper, any image-generation model.
Speech-to-text from Apple's Speech framework needs a permission prompt: do not use it.
Hosted vision/speech APIs: use a local stub in the documented request/response shape, replies labelled "example reply".
- orders_ep12.json (added by ep12): the 7 orders above unchanged plus 23 more made-up orders BK-1101 to BK-1123 (one per test receipt in code/ep12; built by code/ep12/make_orders.py, seed 12).

Added 2026-12-25 (user approved the download): openai/whisper-tiny (model.safetensors, 151 MB) and
openai/clip-vit-base-patch32 (pytorch_model.bin, 605 MB) in the HF cache. Use with HF_HUB_OFFLINE=1.
