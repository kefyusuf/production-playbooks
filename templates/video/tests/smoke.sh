#!/usr/bin/env bash
set -euo pipefail
base="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT
mkdir -p "$temp/examples"
cp "$base/render.py" "$temp/"
cp "$base/examples/"{make-demo.py,captions.srt} "$temp/examples/"
cd "$temp"
export XDG_CACHE_HOME="$temp/.cache"
python3 examples/make-demo.py
args=(--intro work/intro.mp4 --demo work/demo.mp4 --outro work/outro.mp4 --captions examples/captions.srt --output out/demo.mp4)
python3 render.py "${args[@]}"
ffprobe -v error -show_entries stream=width,height,codec_name:format=duration -of default=nw=1 out/demo.mp4
sha="$(sha256sum out/demo.mp4)"
if python3 render.py "${args[@]}"; then echo "Unexpected overwrite"; exit 1; fi
test "$sha" = "$(sha256sum out/demo.mp4)"
if python3 render.py --intro work/intro.mp4 --demo work/intro.mp4 --outro work/outro.mp4 --captions examples/captions.srt --output out/short.mp4; then
  echo "Short input unexpectedly passed"; exit 1
fi
test ! -e out/short.mp4
echo 'Smoke checks passed'
