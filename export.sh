#!/bin/bash
# Render frames then encode to MP4
FRAMES_DIR="output/frames"
OUT_FILE="output/fight.mp4"

if [ -z "$(ls -A $FRAMES_DIR)" ]; then
  echo "No frames found in $FRAMES_DIR — run the fight recorder first."
  exit 1
fi

ffmpeg -y \
  -framerate 60 \
  -i "$FRAMES_DIR/frame_%05d.png" \
  -c:v libx264 \
  -preset slow \
  -crf 18 \
  -pix_fmt yuv420p \
  "$OUT_FILE"

echo "Done: $OUT_FILE"
