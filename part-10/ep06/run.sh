#!/bin/sh
# Make the audio, replay every REPL line (real whisper-tiny, offline, CPU), run whole.py, the noise sweep, draw the pictures.
cd "$(dirname "$0")"
unset OPENAI_API_KEY ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TRANSFORMERS_VERBOSITY=error PYTHONWARNINGS=ignore STT_MODEL=openai/whisper-tiny
U="uv run --no-project --python 3.12 --with numpy --with scipy --with matplotlib --with jiwer --with torch --with transformers python -I"
./make_audio.sh
$U replay.py
echo "===== whole.py"
$U whole.py
echo "===== sweep.py"
$U sweep.py
$U draw.py
