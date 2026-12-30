#!/bin/sh
# Start the stub and Bookshop Helper ("before": whole records), replay part 1,
# run the nightly backup job, restart the helper with MINIMISE=1 ("after"),
# replay part 2, then stop everything. No paid API is called: the SDK talks to
# the local stub on 127.0.0.1:8201 with a placeholder key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
for p in 8200 8201; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
rm -rf data
export ANTHROPIC_API_KEY=sk-ant-placeholder MODEL=example-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8201 USER_SALT=placeholder-salt
U="uv run --no-project --with anthropic python -I"
wait_port() { for i in $(seq 1 60); do lsof -ti tcp:$1 >/dev/null && return; sleep 0.5; done; echo "port $1 never opened"; }
$U stub.py & S=$!
$U helper.py & H=$!
trap 'kill $S $H 2>/dev/null' EXIT
wait_port 8201; wait_port 8200
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['r','1']; exec(open('replay.py').read())"
kill $H; wait $H 2>/dev/null
echo "===== shell: nightly backup job"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('backup_job.py').read())"
MINIMISE=1 $U helper.py & H=$!
wait_port 8200
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['r','2']; exec(open('replay.py').read())"
