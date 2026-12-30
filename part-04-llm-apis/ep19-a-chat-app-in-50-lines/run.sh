#!/bin/sh
# Start the local stub, drive chat.py (piped here-doc, then a
# pseudo-terminal for a true screen transcript), stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 15); do lsof -ti tcp:18619 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18619
echo "===== 1. here-doc into chat.py"
$U chat.py <<'IN'
How many eggs?
And milk?

Do we have flour?
quit
IN
echo "===== stub hits"; curl -s $ANTHROPIC_BASE_URL/_hits; echo
echo "===== 2. input ends with no quit (EOF)"
printf 'How many eggs?\n' | $U chat.py
echo "===== 3. typed in a pseudo-terminal, with planned 529s"
curl -s -X POST $ANTHROPIC_BASE_URL/_plan -d '[]' >/dev/null
H0=$(curl -s $ANTHROPIC_BASE_URL/_hits)
$U drive.py
echo "hits before: $H0  after: $(curl -s $ANTHROPIC_BASE_URL/_hits)"
echo "===== 4. no history (hook)"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
