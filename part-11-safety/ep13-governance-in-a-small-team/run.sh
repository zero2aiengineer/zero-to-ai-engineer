#!/bin/sh
# Safe AI #13: rebuild the demo repo and replay every command shown on screen.
# Local only: no server, no network, no API key, no model. Made-up team and data.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export SHOP_DATA="${SHOP_DATA:-$(cd ../shared 2>/dev/null && pwd)}"
export TODAY=2026-12-22 GIT_AUTHOR_DATE="2026-12-22T10:00:00Z" GIT_COMMITTER_DATE="2026-12-22T10:00:00Z"
export PYTHONDONTWRITEBYTECODE=1
./setup_demo.sh > /dev/null
python3 -I -B -u replay.py > "${OUT:-replay.out}" 2>&1
rm -rf demo   # the demo repo is rebuilt on every run
