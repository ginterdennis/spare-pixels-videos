#!/usr/bin/env bash
# mux: two-pass loudnorm to -14 LUFS (one pass lands ~-15 on this short clip), AAC at 48 kHz (Instagram rejects >48 kHz)
set -e
cd "$(dirname "$0")"
OUT=../../videos/061-candy-order.mp4
J=$(ffmpeg -hide_banner -i v061.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true"
ffmpeg -v error -y -i v061.silent.mp4 -i v061.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -af "$AF" -ar 48000 -shortest -movflags +faststart ${OUT%.mp4}.tmp.mp4
mv ${OUT%.mp4}.tmp.mp4 $OUT
echo $OUT
