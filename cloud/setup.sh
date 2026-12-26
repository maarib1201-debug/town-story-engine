#!/usr/bin/env bash
# One-command setup for a Linux cloud machine with no graphics card (Claude Code on the web).
# Safe to run again: finished steps are skipped or are quick.
#
#     bash cloud/setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"

# 1. system libraries: FFmpeg, plus Mesa so Blender can draw in software
pkgs=(ffmpeg libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri libxi6 libxrender1 libxfixes3 libxxf86vm1 libxkbcommon0 libsm6 libice6)
missing=()
for p in "${pkgs[@]}"; do
  if [ "$p" = ffmpeg ] && command -v ffmpeg >/dev/null; then continue; fi
  dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p")
done
if [ ${#missing[@]} -gt 0 ]; then
  SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
  $SUDO apt-get update -qq || true          # a blocked extra package list must not stop the install
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${missing[@]}"
fi

# 2. Python 3.13 with the project's packages, Blender (the official "bpy" package) and the offline voice
command -v uv >/dev/null || pip install -q uv
[ -x .venv/bin/python ] || uv venv -q --python 3.13 --seed .venv
uv pip install -q --python .venv/bin/python -r requirements.txt -r cloud/requirements-cloud.txt

# 3. a "blender" command that runs on bpy
printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/cloud/blender_bpy.py" "$@"\n' "$ROOT" "$ROOT" > .venv/bin/blender
chmod +x .venv/bin/blender

# 4. personal settings (never committed)
[ -f settings.json ] || cp settings.example.json settings.json
[ -f keys.env ] || cp keys.example.env keys.env
.venv/bin/python - <<'PY'
import json, os
s = json.load(open("settings.json"))
s["blender"] = os.path.abspath(".venv/bin/blender")
s["render_jobs"] = 2
s["final_samples"] = 8          # software graphics: full 1080x1920, lighter anti-aliasing, no ray tracing
s["final_quality"] = "preview"
json.dump(s, open("settings.json", "w"), indent=2)
PY

# 5. check everything and download the Kokoro voice model (about 340 MB, first time only)
.venv/bin/python setup_check.py --kokoro
echo
echo "Ready. Make a video with:  .venv/bin/python make_video.py <command>"
