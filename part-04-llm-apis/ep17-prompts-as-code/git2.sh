#!/bin/sh
# Second commit: one new line in the prompt, reviewed as a diff.
cd "$(dirname "$0")/pantry"
G="git -c user.name=Sam -c user.email=sam@example.com"
export GIT_AUTHOR_DATE="2026-12-03T14:30:00+00:00" GIT_COMMITTER_DATE="2026-12-03T14:30:00+00:00"
python3 - <<'PY'
p = "prompts/total.txt"
lines = open(p).read().split("\n")
lines.insert(3, 'If it is not listed, reply {"total": null}.')
open(p, "w").write("\n".join(lines))
PY
echo '$ git diff -U1'; $G --no-pager diff -U1
echo '$ git commit -am "Say null when an item is missing"'; $G commit -am "Say null when an item is missing"
echo '$ git log --oneline prompts/total.txt'; $G --no-pager log --oneline prompts/total.txt
echo '$ git show HEAD~1:prompts/total.txt | head -4'; $G --no-pager show HEAD~1:prompts/total.txt | head -4
