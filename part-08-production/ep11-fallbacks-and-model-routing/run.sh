#!/bin/sh
# Start both local model stubs and Bookshop Helper, replay every REPL line
# shown in Production #11, run count.py, traffic.py, labelled.py, stop all.
cd "$(dirname "$0")"
rm -f helper/fallback.log
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key
export PRIMARY_MODEL=stub-primary BACKUP_MODEL=stub-backup SMALL_MODEL=stub-small
export PRIMARY_URL=http://127.0.0.1:8971 BACKUP_URL=http://127.0.0.1:8972
$U stub.py primary 8971 & P=$!
$U stub.py backup 8972 & B=$!
(cd helper && exec $U app.py) & A=$!
trap 'kill $P $B $A' EXIT
for i in $(seq 1 30); do
  lsof -ti tcp:8970 >/dev/null && lsof -ti tcp:8971 >/dev/null && lsof -ti tcp:8972 >/dev/null && break; sleep 1
done
$U replay.py > replay.out 2>replay.err
{ echo '$ tail -3 fallback.log'; tail -3 helper/fallback.log; } > logs.out
$U count.py > count.out
$U traffic.py > traffic.out
$U labelled.py > labelled.out
