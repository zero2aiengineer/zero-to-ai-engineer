#!/bin/sh
# First commit, with a fixed author, committer and date so the hash is real and repeatable.
cd "$(dirname "$0")/pantry"
rm -rf .git __pycache__ .pytest_cache; cp ../total_v1.txt prompts/total.txt
G="git -c user.name=Sam -c user.email=sam@example.com -c init.defaultBranch=main"
export GIT_AUTHOR_DATE="2026-12-01T09:00:00+00:00" GIT_COMMITTER_DATE="2026-12-01T09:00:00+00:00"
echo '$ git init -q'; $G init -q
echo '$ git add .'; $G add .
echo '$ git commit -m "First prompt and code"'; $G commit -m "First prompt and code"
