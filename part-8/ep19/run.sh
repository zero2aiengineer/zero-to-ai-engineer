#!/bin/sh
# Production #19: run everything for real on this machine, then stop it all.
# The model is a local stub (example replies). The key is a placeholder.
# Nothing is pushed; no registry login; no paid API is called.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
HP=8190 SP=8191 CP=8192 CP2=8193
for p in $HP $SP $CP $CP2; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
PY="uv run --no-project --with-requirements requirements.txt"
now() { python3 -c 'import time; print(time.time())'; }
since() { python3 -c "import time; print(f'{time.time() - $1:.1f} s')"; }
run() { echo "\$ $*"; sh -c "$*" 2>&1; echo "[exit $?]"; }
waitfor() { for i in $(seq 60); do curl -s -o /dev/null "$1" && return 0; sleep 0.5; done; return 1; }
cleanup() { kill $S $H 2>/dev/null; docker rm -f ep19-helper ep19-shell ep19-b >/dev/null 2>&1; }
trap cleanup EXIT

$PY python -I stub.py $SP & S=$!
waitfor http://127.0.0.1:$SP/ 2>/dev/null; sleep 1

echo "===== env (MODEL not set yet)"
export ANTHROPIC_BASE_URL=http://127.0.0.1:$SP ANTHROPIC_API_KEY=placeholder-not-a-key
run "$PY uvicorn app.main:app --host 127.0.0.1 --port $HP 2>&1 | tail -1"
export MODEL=example-model
$PY uvicorn app.main:app --host 127.0.0.1 --port $HP > helper.log 2>&1 & H=$!
waitfor http://127.0.0.1:$HP/healthz
echo "--- first log lines"; head -4 helper.log

echo "===== factor"
run "grep -n 'environ' app/main.py"
run "grep -rn 'sk-ant' app/ Dockerfile | wc -l"

echo "===== health"
run "curl -s '127.0.0.1:$HP/ask?q=Night+Trains%3F' | python3 -m json.tool"
run "curl -s -w ' %{http_code}\n' 127.0.0.1:$HP/healthz"
run "curl -s -w ' %{http_code}\n' 127.0.0.1:$HP/readyz"
kill $S; wait $S 2>/dev/null; echo "(stub stopped)"
run "curl -s -w ' %{http_code}\n' 127.0.0.1:$HP/healthz"
run "curl -s -w ' %{http_code}\n' 127.0.0.1:$HP/readyz"
$PY python -I stub.py $SP & S=$!
sleep 3; echo "(stub started again)"
run "curl -s -w ' %{http_code}\n' 127.0.0.1:$HP/readyz"
kill -TERM $H; wait $H 2>/dev/null
echo "--- helper.log (local uvicorn)"; cat helper.log

echo "===== workers"
$PY uvicorn app.main:app --host 127.0.0.1 --port $HP --workers 2 > workers.log 2>&1 & H=$!
waitfor http://127.0.0.1:$HP/healthz; sleep 2
run "sh pids.sh 8"
PP=$(sed -n 's/.*Started parent process \[\([0-9]*\)\].*/\1/p' workers.log)
WP=$(sed -n 's/.*Started server process \[\([0-9]*\)\].*/\1/p' workers.log | paste -sd, -)
run "ps -o pid,ppid,rss -p $PP,$WP"
kill -TERM $H; wait $H 2>/dev/null
echo "--- workers.log"; cat workers.log

echo "===== build"
run "docker build -q -t bookshop-helper:ep19 ."
run "docker image ls bookshop-helper:ep19 --format '{{.Repository}}:{{.Tag}} {{.Size}}'"

echo "===== run"
run "cat .env"
run "docker run -d --name ep19-helper -p 127.0.0.1:$CP:8000 --env-file .env bookshop-helper:ep19 >/dev/null"
sleep 8
run "docker ps -f name=ep19-helper --format '{{.Status}}'"
run "curl -s '127.0.0.1:$CP/ask?q=Night+Trains%3F'"
run "docker run -d --name ep19-b -p 127.0.0.1:$CP2:8000 --env-file .env.b bookshop-helper:ep19 >/dev/null"
sleep 5
run "curl -s '127.0.0.1:$CP2/ask?q=Night+Trains%3F'"
docker rm -f ep19-b >/dev/null

echo "===== sigterm"
curl -s -X POST -H 'content-type: application/json' -d '{"s": 3}' 127.0.0.1:$SP/_delay; echo " (made-up latency on)"
(curl -s -w ' %{http_code}' "127.0.0.1:$CP/ask?q=Night+Trains%3F" > inflight.out) &
sleep 1
T0=$(now)
run "docker stop ep19-helper"
echo "docker stop took $(since $T0)"
sleep 0.5
echo "in-flight request got:"; cat inflight.out; echo
run "docker inspect -f '{{.State.ExitCode}}' ep19-helper"
run "docker logs ep19-helper 2>&1 | cut -c11-58 | grep -E 'Waiting for conn|shutdown:'"
echo "--- full container log"; docker logs ep19-helper 2>&1 | grep -v healthz
curl -s -X POST -H 'content-type: application/json' -d '{"s": 0}' 127.0.0.1:$SP/_delay; echo " (latency off)"

echo "===== shellform"
run "diff Dockerfile Dockerfile.shell"
run "docker build -q -f Dockerfile.shell -t bookshop-helper:shell ."
run "docker run -d --name ep19-shell --env-file .env bookshop-helper:shell >/dev/null"
sleep 6
run "docker top ep19-shell -o pid,args | cut -c21-64"
T0=$(now)
run "docker stop ep19-shell"
echo "docker stop took $(since $T0)"
run "docker inspect -f '{{.State.ExitCode}}' ep19-shell"
run "docker logs ep19-shell 2>&1 | grep -c 'shutdown:'"

echo "===== leak"
run "diff Dockerfile Dockerfile.bad"
run "docker build -q -f Dockerfile.bad -t bookshop-helper:bad ."
run "docker history --no-trunc --format '{{.CreatedBy}}' bookshop-helper:bad | grep sk-ant"
run "docker inspect -f '{{json .Config.Env}}' bookshop-helper:bad | tr ',' '\n' | grep ANTHROPIC"

echo "===== gitdiff"
rm -rf gitdemo; mkdir gitdemo; cp -r app gitdemo/; cp check_secrets.sh gitdemo/
rm -rf gitdemo/app/__pycache__
( cd gitdemo && git init -q && git add . && git -c user.name=demo -c user.email=demo@example.com commit -qm start )
sed -i '' 's|^# ANTHROPIC_API_KEY: the SDK reads it from env|API_KEY = "sk-ant-FAKE-placeholder"  # quick test|' gitdemo/app/main.py
run "cd gitdemo && git diff -U0 | tail -2"
run "cd gitdemo && sh check_secrets.sh"
( cd gitdemo && git checkout -q app/main.py )
run "cd gitdemo && sh check_secrets.sh"

echo "===== fix"
run "docker history --no-trunc --format '{{.CreatedBy}}' bookshop-helper:ep19 | grep -c sk-ant"
run "docker inspect -f '{{json .Config.Env}}' bookshop-helper:ep19 | tr ',' '\n' | grep -c ANTHROPIC"
run "cat .dockerignore"
docker rm -f ep19-helper ep19-shell >/dev/null; docker image rm bookshop-helper:bad bookshop-helper:shell >/dev/null
echo "===== done"
