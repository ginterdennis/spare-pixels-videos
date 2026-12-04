#!/usr/bin/env bash
# mux: two-pass loudnorm to -14 LUFS, AAC at 48 kHz (Instagram rejects >48 kHz). Silent render in /tmp/claude-0/t064.
set -e
cd "$(dirname "$0")"
SIL=/tmp/claude-0/t064/v064.silent.mp4
OUT=../../videos/064-which-one-falls.mp4
J=$(ffmpeg -hide_banner -i v064.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true"
ffmpeg -v error -y -i $SIL -i v064.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -af "$AF,alimiter=limit=0.78:attack=2:release=60:level=false" -ar 48000 -shortest -movflags +faststart ${OUT%.mp4}.tmp.mp4
mv ${OUT%.mp4}.tmp.mp4 $OUT
echo $OUT
