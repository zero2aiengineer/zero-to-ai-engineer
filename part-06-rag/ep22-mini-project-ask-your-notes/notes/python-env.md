---
title: Python setup and tools
topic: tools
updated: 2026-04-01
---
## Virtual environments
A virtual environment keeps one project's packages apart from another's.

## uv run --with
uv run --with rank-bm25 python script.py runs the script with that package for this run only, without installing it into the project.

## Keys in environment variables
An API key lives in an environment variable, such as ANTHROPIC_API_KEY, never in the code or in git.
