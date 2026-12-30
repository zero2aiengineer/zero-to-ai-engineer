#!/bin/sh
# See and Hear #13: make the media (Pillow drawing, fpdf2 PDF, macOS say),
# replay every REPL line on screen, rebuild the film pictures and modules.
# No model, no API, no key, no network beyond uv fetching packages.
cd "$(dirname "$0")"
U="uv run --no-project --python 3.12 --with pillow --with pypdf --with fpdf2 python -I -B"
$U make_media.py
$U replay.py > replay.out 2>&1
