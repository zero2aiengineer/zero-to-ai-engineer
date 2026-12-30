#!/bin/sh
# Run a script against the local stub. Placeholder key; base URL is 127.0.0.1.
cd "$(dirname "$0")"
export ANTHROPIC_API_KEY=placeholder-for-local-stub
export ANTHROPIC_BASE_URL=http://127.0.0.1:18402
export MODEL=example-model-id
uv run --no-project --with anthropic --with pydantic python -I "$@"
