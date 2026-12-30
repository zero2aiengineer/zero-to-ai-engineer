#!/bin/sh
# Start the local stub on a free port, replay every REPL line, stop the stub. Nothing leaves this machine.
cd "$(dirname "$0")"
SHARED=${SHARED:-$(cd ../shared 2>/dev/null && pwd)}
export SHARED
U="uv run --no-project python -I"
STUB_PORT=$(python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])")
export STUB_PORT STUB_URL=http://127.0.0.1:$STUB_PORT
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 1; done
afinfo /dev/null >/dev/null 2>&1
$U replay.py
echo "===== whole.py"
$U whole.py
afinfo order.aiff | grep "Data format"
rm -f *.aiff *.wav *.m4a  # audio is rebuilt each run (files up to 336 KB)
