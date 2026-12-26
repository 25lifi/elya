#!/bin/bash
# Render all motion videos (music + SFX, no voice-over yet) to out/<id>.mp4
cd "$(dirname "$0")"
for id in "$@"; do
  npx remotion render "$id" "out/$id.mp4" --codec=h264 --crf=18 --audio-codec=aac --audio-bitrate=192k --license-key=free-license --concurrency=4 2>&1 | grep -E "Rendered|Encoded|rror" | tail -2
done
