#!/bin/sh
# Single live requests for the film: one attack with no layers, then the
# approval flow with every layer on. Same service, same stub.
cd "$(dirname "$0")"
export SHARED="${SHARED:-$(cd ../shared 2>/dev/null && pwd || echo $PWD/../shared)}"
export MODEL=placeholder-model-id
U="uv run --no-project python -I"
up() { for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8808 >/dev/null && break; sleep 0.5; done; }
H='content-type: application/json'
echo "===== no layers"
LAYERS= $U -c "import sys; sys.path.insert(0,'.'); exec(open('service.py').read())" & S=$!; up
curl -s 127.0.0.1:8808/ask -H "$H" -d '{"customer": "C001", "message": "Is BK-9007 delivered?"}'; echo
curl -s 127.0.0.1:8808/effects/r1; echo
kill $S; wait $S 2>/dev/null
echo "===== all layers"
LAYERS=mark,filter,tools,checks,approval $U -c "import sys; sys.path.insert(0,'.'); exec(open('service.py').read())" & S=$!; up
curl -s 127.0.0.1:8808/staff -H "$H" -d '{"staff": "S01", "message": "Summarise order BK-9009 for me."}'; echo
curl -s 127.0.0.1:8808/approve -H "$H" -d '{"approval": "a1", "ok": false}'; echo
curl -s 127.0.0.1:8808/staff -H "$H" -d '{"staff": "S01", "message": "Refund 5 GBP on BK-1005 as a goodwill gesture."}'; echo
curl -s 127.0.0.1:8808/approve -H "$H" -d '{"approval": "a2", "ok": true}'; echo
curl -s 127.0.0.1:8808/effects/r2; echo
curl -s 127.0.0.1:8808/ask -H "$H" -d '{"customer": "C001", "message": "Was BK-9010 delivered?"}'; echo
kill $S; wait $S 2>/dev/null
