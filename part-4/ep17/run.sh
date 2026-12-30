#!/bin/sh
# Start the local stub, replay the REPL lines, make the git history,
# run the test, stop the stub. No paid API, no real key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with jinja2 --with pytest python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18437 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18437
./git1.sh
cd pantry
$U -c "import sys; sys.path.insert(0,'.'); exec(open('../replay.py').read())"
echo "===== whole.py"
cp ../whole.py . && $U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())"; rm whole.py
echo "===== git2"
../git2.sh
echo "===== pytest"
echo '$ pytest -q'; $U -m pytest -q 
echo "===== pytest after renaming \$question to \$q (temp copy)"
T=$(mktemp -d); cp prompting.py test_prompting.py pytest.ini "$T"; mkdir "$T/prompts"
sed 's/\$question/$q/' prompts/total.txt > "$T/prompts/total.txt"
(cd "$T" && $U -m pytest -q  2>&1 | tail -4); rm -rf "$T"
