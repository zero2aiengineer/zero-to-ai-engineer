#!/bin/sh
# Build the demo repo from repo/: a real git repo with the pre-commit hook, one real
# gate run (G-001) and the first two change-log entries. Made-up team; fixed dates.
set -e
cd "$(dirname "$0")"
rm -rf demo && cp -R repo demo && rm -rf demo/gates/* demo/changes.jsonl demo/incidents/*.md demo/__pycache__
cd demo
git init -q -b main
git config user.name ben && git config user.email ben@example.com
git config core.hooksPath .git/hooks
printf '#!/bin/sh\nexec python3 -I check_changes.py\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
printf '__pycache__/\n' > .gitignore
TODAY=2026-12-01 python3 -I gate.py > /dev/null
TODAY=2026-12-01 python3 -I log_change.py prompt G-001 asha "first prompt" > /dev/null
TODAY=2026-12-01 python3 -I log_change.py model G-001 cleo "first model" > /dev/null
git add -A && git commit -q -m "Bookshop Helper with governance"
