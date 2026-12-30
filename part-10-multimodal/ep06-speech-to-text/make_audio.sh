#!/bin/sh
# Make the customer voice message with macOS say, then a 16 kHz mono 16-bit WAV.
cd "$(dirname "$0")"
say -v Daniel -o voice.aiff "Hi, where is order BK-1003?"
afconvert -f WAVE -d LEI16@16000 -c 1 voice.aiff voice.wav
afinfo voice.wav | grep -E "Data format|estimated duration|audio bytes|audio packets"
ls -l voice.wav | awk '{print $5, $9}'
