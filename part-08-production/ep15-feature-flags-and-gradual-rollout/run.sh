#!/bin/sh
# Start the stub and the helper, replay the REPL lines, swap in the helper
# without the flag, replay again, then stop everything. No paid API is called;
# the key is a placeholder the stub ignores.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic python -I"
for p in 8150 8151; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model ANTHROPIC_BASE_URL=http://127.0.0.1:8151
cp flags.start.json flags.json
$U stub.py & S=$!
$U helper.py & H=$!
trap 'kill $S $H 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8150 >/dev/null && lsof -ti tcp:8151 >/dev/null && break; sleep 1; done
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['r','1']; exec(open('replay.py').read())"
echo "===== shell: remove the flag"
echo "$ diff helper.py helper_noflag.py | grep -c '^<'"
diff helper.py helper_noflag.py | grep -c '^<'
echo "$ diff helper.py helper_noflag.py | grep -c '^>'"
diff helper.py helper_noflag.py | grep -c '^>'
kill $H; wait $H 2>/dev/null
echo '{}' > flags.json
echo "$ grep -c 'on(\"recs\"' helper_noflag.py"; grep -c 'on("recs"' helper_noflag.py
$U helper_noflag.py & H=$!
for i in $(seq 1 30); do lsof -ti tcp:8150 >/dev/null && break; sleep 1; done
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['r','2']; exec(open('replay.py').read())"
