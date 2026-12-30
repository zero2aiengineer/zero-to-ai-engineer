#!/bin/sh
# Capstone 4 (small model replaces large).
# Episode 10 (plan): build the stub's example replies, check the plan, count the candidates, measure the
#   large-model baseline (local stub on 127.0.0.1) and write results/baseline.json + teacher_labels.jsonl.
# Episode 11 (build): train both students on the teacher's labels, choose one and its threshold on
#   out-of-fold training predictions, score test and hard, serve it with FastAPI on a free 127.0.0.1 port
#   (fallback: anthropic SDK → local stub), measure latency, write results/build.json, stop the servers.
# Episode 12 (evaluate and ship): score the served router on a new held-out set, one attempt to cut the
#   fallback rate (v2), drift, cost, latency, rollback drill → results/eval.json; then the release gate:
#   episode 10's targets block both versions; targets v2 (CHANGELOG.md) pass v2, which is copied to models/.
# No real model, no API, no real key, no network: cached models only (HF_HUB_OFFLINE=1), placeholder key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ROUTER_MODE
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL="${MODEL:-example-large-model}"
PKG="--with scikit-learn==1.10.0 --with pyyaml==6.0.2 --with tokenizers --with torch==2.16.0 --with transformers==5.27.1 --with peft==0.22.0"
SRV="--with anthropic==2.25.0 --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0"
uv run --offline --no-project $PKG python -B -m distil "$@" || exit 1
uv run --offline --no-project $PKG $SRV python -B -m distil.build 2>&1 | grep -v -E "^Warning: You are sending unauthenticated"
uv run --offline --no-project $PKG $SRV --with scipy==1.18.1 python -B -m distil.evaluate 2>&1 \
  | grep -v -E "^Warning: You are sending unauthenticated"
G="uv run --offline --no-project $PKG python -B -m distil.gate"
$G v1; echo "gate exit $?"                       # episode 10's targets: BLOCKED (expected, see CHANGELOG.md)
$G v2; echo "gate exit $?"                       # BLOCKED too
$G --targets v2 v1; echo "gate exit $?"          # targets v2: v1 still BLOCKED (hard-set fallback)
$G --targets v2 --ship v2; echo "gate exit $?"   # targets v2: OK → models/ = v2
