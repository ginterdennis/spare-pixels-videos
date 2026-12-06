#!/usr/bin/env bash
# mux: Remotion-free skia render (already standard range); loudnorm -14 LUFS, AAC at 48 kHz (Instagram/YouTube safe)
set -e
cd "$(dirname "$0")"
OUT=../../../videos/068-wwintf-squares-v2.mp4
ffmpeg -v error -y -i v068.silent.mp4 -i v068.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -shortest -movflags +faststart ${OUT%.mp4}.tmp.mp4
mv ${OUT%.mp4}.tmp.mp4 $OUT
echo $OUT
