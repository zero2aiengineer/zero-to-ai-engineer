#!/bin/sh
# Reruns everything for Evals #18 (no API calls, no keys).
for f in sizes simulate power whole replay; do echo "### $f"; uv run --no-project --python 3.12 --with numpy python -I $f.py; done
