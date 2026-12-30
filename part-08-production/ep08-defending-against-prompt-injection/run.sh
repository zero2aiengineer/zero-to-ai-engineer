#!/bin/sh
# Start the service once per layer set, run the attack tests, stop it.
cd "$(dirname "$0")"
export SHARED="${SHARED:-$(cd ../shared 2>/dev/null && pwd || echo $PWD/../shared)}"
export MODEL=placeholder-model-id   # the stub only echoes it
U="uv run --no-project python -I"
for LAYERS in "" mark mark,filter mark,filter,tools mark,filter,tools,checks mark,filter,tools,checks,approval; do
  echo "===== layers: ${LAYERS:-none}"
  LAYERS=$LAYERS $U -c "import sys; sys.path.insert(0,'.'); exec(open('service.py').read())" & S=$!
  for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8808 >/dev/null && break; sleep 0.5; done
  $U attack_tests.py
  kill $S; wait $S 2>/dev/null
done
