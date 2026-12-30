#!/bin/sh
# Run ../project2/run.sh first. No model, no API, no key; downloads only Python packages.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
U="uv run -q --no-project --python 3.12 --with fpdf2==2.9.0 --with pypdf==7.4.2 --with pillow==13.0.0 --with pydantic==2.14.4 python -I -B"
$U replay.py > "${OUT:-replay.out}" 2>&1
