#!/bin/sh
# Toy diffusion model (toy, not a real model). Everything runs on this machine; nothing is downloaded but Python packages.
# 1) train (about 22 minutes on CPU on one machine; skipped if toy.pt exists), 2) draw the training samples,
# 3) plot the loss, 4) replay every REPL line shown in the film and save the film's pictures.
cd "$(dirname "$0")"
U="uv run --no-project --with torch --with numpy --with pillow python -I"
[ -f toy.pt ] || $U train.py 6000
uv run --no-project --with numpy --with pillow python -I drawings.py
uv run --no-project --with numpy --with matplotlib python -I lossplot.py
$U replay.py > replay-new.out 2>&1
diff replay.out replay-new.out && echo "replay matches replay.out" || echo "differences above (timings vary by machine)"
