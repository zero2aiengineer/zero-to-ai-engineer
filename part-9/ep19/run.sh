#!/bin/sh
# Episode 19: rerun everything (local files only; nothing downloaded but the huggingface_hub package).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run -q --no-project --with huggingface_hub python -I"
{
echo '$ python licences19.py'; $UV licences19.py
echo '$ python files19.py'; $UV files19.py
echo '$ python check19.py'; $UV check19.py || echo "exit $?"
echo '$ python check19.py --saved'; $UV check19.py --saved || echo "exit $?"
$UV replay19.py
} > film.out
