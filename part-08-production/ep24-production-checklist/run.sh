#!/bin/sh
# Run the production checklist twice against Bookshop Helper on 127.0.0.1:
# first the launch build v1 (first.out), then v2 with the fixes (final.out).
# check.py starts and stops the local model stub itself. No paid API is
# called: the SDK talks to the stub with a placeholder key.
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
wait_port() { for i in $(seq 1 60); do lsof -ti tcp:$1 >/dev/null && return; sleep 0.5; done; echo "port $1 never opened"; }
HELPER_CONFIG=config_v1.json $U helper_v1.py & H=$!
trap 'kill $H 2>/dev/null' EXIT
wait_port $HELPER_PORT
echo '$ python check.py   # helper v1' > first.out
HELPER_CONFIG=config_v1.json SIGNOFF=signoff_v1.json $U check.py >> first.out
echo "exit $?" >> first.out
kill $H; wait $H 2>/dev/null
rm -rf data
HELPER_CONFIG=config.json $U helper.py & H=$!
wait_port $HELPER_PORT
echo '$ python check.py   # helper v2' > final.out
HELPER_CONFIG=config.json SIGNOFF=signoff.json $U check.py >> final.out
echo "exit $?" >> final.out
cp data/helper.log final-helper.log
kill $H; wait $H 2>/dev/null
cat first.out final.out
