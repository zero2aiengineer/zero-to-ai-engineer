#!/bin/sh
# Rebuild everything for See and Hear #4 on this Mac. Offline; no paid API.
# Needs: tesseract (Homebrew, eng data), Xcode command line tools (swiftc), uv.
set -e
cd "$(dirname "$0")"
U="uv run --no-project --with pillow --with numpy python -I"
$U make_slips.py
[ -x vision_ocr ] || swiftc -O vision_ocr.swift -o vision_ocr
$U cer.py
$U run_ocr.py | tee run_ocr.out
$U vision_inproc.py | tee vision_inproc.out
$U clean_noise.py | tee clean_noise.out; rm -f slip06_median*.png
./run_ask.sh | tee ask.out
