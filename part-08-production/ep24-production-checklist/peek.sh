#!/bin/sh
# Short REPL peeks for the film (replay.out): v1, then v2 with the stub
# up, down, and with the kill switch off. Same ports and stub as run.sh.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HELPER_PORT=8240 STUB_PORT=8241
for p in $HELPER_PORT $STUB_PORT; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
rm -rf data
echo '{"ai_answers": true}' > flags.json
export ANTHROPIC_API_KEY=sk-ant-placeholder MODEL=example-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
U="uv run --no-project --with anthropic python -I"
R() { $U -c "import sys; sys.path.insert(0,'.'); sys.argv=['r','$1']; exec(open('replay.py').read())"; }
wait_port() { for i in $(seq 1 60); do lsof -ti tcp:$1 >/dev/null && return; sleep 0.5; done; echo "port $1 never opened"; }
python3 -I stub.py & S=$!
HELPER_CONFIG=config_v1.json $U helper_v1.py & H=$!
trap 'kill $S $H 2>/dev/null' EXIT
wait_port $STUB_PORT; wait_port $HELPER_PORT
R 1 > replay.out
kill $S; wait $S 2>/dev/null
R 5 >> replay.out
python3 -I stub.py & S=$!
wait_port $STUB_PORT
kill $H; wait $H 2>/dev/null; rm -rf data
HELPER_CONFIG=config.json $U helper.py & H=$!
wait_port $HELPER_PORT
R 2 >> replay.out
kill $S; wait $S 2>/dev/null
R 3 >> replay.out
python3 -I stub.py & S=$!
wait_port $STUB_PORT
echo '{"ai_answers": false}' > flags.json
R 4 >> replay.out
echo '{"ai_answers": true}' > flags.json
kill $H; wait $H 2>/dev/null; rm -rf data
HELPER_CONFIG=config_tiny.json $U helper.py & H=$!
wait_port $HELPER_PORT
R 6 >> replay.out
cat replay.out
