#!/bin/sh
# Four customer voice notes made with macOS say, as 16 kHz mono 16-bit WAV (See and Hear #12).
cd "$(dirname "$0")"
mkdir -p voice
n=1
while IFS= read -r line; do
  say -v Daniel -o voice/v$n.aiff "$line"
  afconvert -f WAVE -d LEI16@16000 -c 1 voice/v$n.aiff voice/v$n.wav
  rm voice/v$n.aiff
  printf "v%s.wav %s s\n" $n "$(afinfo voice/v$n.wav | awk '/estimated duration/ {print $3}')"
  n=$((n+1))
done <<'TXT'
Hi, order BK-1004 arrived with a torn cover.
Please cancel order BK-1107, I bought it twice.
The receipt for Night Trains shows the wrong total.
Can I collect order BK-1112 from the York shop on Friday?
TXT
