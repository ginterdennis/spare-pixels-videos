#!/bin/bash
# Full build: timeline -> score -> loudness -> Remotion render -> colour fix + mux.
set -euo pipefail
cd /home/claude/rsa
CHROME=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
mkdir -p out
python3 tools/build_timing.py
python3 tools/score.py
ffmpeg -y -loglevel error -i public/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -ac 2 public/mix.wav
npx remotion render src/index.ts RsaRumor out/raw.tmp.mp4 --muted --concurrency=2 \
  --browser-executable="$CHROME" --codec=h264 --crf=16 --log=error
mv out/raw.tmp.mp4 out/raw.mp4
ffmpeg -y -loglevel error -i out/raw.mp4 -i public/mix.wav -map 0:v -map 1:a \
  -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -crf 17 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/final.tmp.mp4
mv out/final.tmp.mp4 out/sigmoid-horizon_rsa-what-if.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,pix_fmt,color_range -of compact out/sigmoid-horizon_rsa-what-if.mp4
