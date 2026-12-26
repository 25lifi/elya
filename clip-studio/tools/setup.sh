#!/usr/bin/env bash
# Sets up the programs the studio starts for a cinema film, beside this folder. Safe to run again: what is there is kept.
#   EffectCraft 0.26.0  the compositor (MIT / Apache-2.0), the official release from GitHub, checked against its published SHA-256
#   Blender 5.3         as the official `bpy` Python module (GPL), in .venv3d
#   fonts               the brand fonts in fonts/ (SIL OFL), installed for this user so EffectCraft finds them
#   Earshot             only with --sound: renders the sound kits again when brands/<id>/sfx/kit is not there (MIT)
#   stage libraries     only with --stage: the JavaScript packages of the laptop-and-phone stage (npm ci), needed to rebuild a stage
# Nothing here is a paid service. Usage: bash tools/setup.sh [--sound] [--stage]
set -euo pipefail
SOUND=0; STAGE=0; for a in "$@"; do case "$a" in --sound) SOUND=1 ;; --stage) STAGE=1 ;; esac; done
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EC_HOME="${EFFECTCRAFT_HOME:-$(dirname "$HERE")/tools/effectcraft}"
VER=0.26.0
case "$(uname -m)" in
  x86_64)  ARCH=x86_64;  SUM=d176035efd5abb0a8b55e387504aa9cf71d00b4fbd562d20f68fadf6fec73757 ;;
  aarch64) ARCH=aarch64; SUM=4a91cf28ab393173e5fee65db7d83b35ca0bf7ac2fa9d1294217603d12973fce ;;
  *) echo "setup: no EffectCraft build is listed here for $(uname -m)"; exit 1 ;;
esac
NAME="effectcraft-$VER-linux-$ARCH"

if [ -x "$EC_HOME/$NAME/bin/effectcraft-cli" ]; then echo "EffectCraft $VER: already at $EC_HOME/$NAME"
else
  mkdir -p "$EC_HOME"; TMP="$(mktemp -d)"
  echo "EffectCraft $VER: downloading the release…"
  curl -fL --retry 3 -o "$TMP/ec.tar.gz" "https://github.com/storytold/effectcraft/releases/download/v$VER/$NAME.tar.gz"
  echo "$SUM  $TMP/ec.tar.gz" | sha256sum -c - || { echo "setup: the download does not match the published SHA-256; nothing was installed"; rm -rf "$TMP"; exit 1; }
  tar -xzf "$TMP/ec.tar.gz" -C "$EC_HOME"; rm -rf "$TMP"; echo "EffectCraft $VER: installed at $EC_HOME/$NAME"
fi
"$EC_HOME/$NAME/bin/effectcraft-cli" --version

if [ -x "$HERE/.venv3d/bin/python" ] && "$HERE/.venv3d/bin/python" -c "import bpy" 2>/dev/null; then echo "Blender: already in .venv3d"
else
  PY="$(command -v python3.13 || true)"; [ -n "$PY" ] || { echo "setup: Blender 5.3's module needs python3.13, which is not on this machine"; exit 1; }
  echo "Blender: installing the bpy module (a large download)…"
  "$PY" -m venv "$HERE/.venv3d"; "$HERE/.venv3d/bin/pip" install --quiet "bpy==5.3.1"
fi
"$HERE/.venv3d/bin/python" -c "import bpy; print('Blender', bpy.app.version_string)"

# words as 3D outlines (tools/word_shapes.py): HarfBuzz shaping, fontTools, shapely in their own small venv
[ -x "$HERE/.venvtext/bin/python" ] && "$HERE/.venvtext/bin/python" -c "import uharfbuzz, fontTools, shapely" 2>/dev/null || { python3 -m venv "$HERE/.venvtext"; "$HERE/.venvtext/bin/pip" install --quiet uharfbuzz fonttools shapely; }
for d in "$HERE"/fonts/*/; do
  n="$(basename "$d")"; mkdir -p "$HOME/.local/share/fonts/$n"; cp -n "$d"* "$HOME/.local/share/fonts/$n/" 2>/dev/null || true
done
command -v fc-cache >/dev/null && fc-cache -f >/dev/null 2>&1 || true
echo "fonts: $(ls "$HERE/fonts" | tr '\n' ' ')"

python3 -c "import numpy, scipy, soundfile, PIL" 2>/dev/null || python3 -m pip install --quiet numpy scipy soundfile pillow
command -v ffmpeg >/dev/null || { echo "setup: ffmpeg is not on this machine (the delivery file needs it)"; exit 1; }

if [ "$SOUND" = 1 ] && [ ! -x "$HERE/.venv/bin/earshot" ]; then
  echo "Earshot: installing…"; python3 -m venv "$HERE/.venv"; "$HERE/.venv/bin/pip" install --quiet "earshot @ git+https://github.com/Leonxlnx/earshot"
fi
[ -x "$HERE/.venv/bin/python" ] && { "$HERE/.venv/bin/python" -c "import cv2" 2>/dev/null || "$HERE/.venv/bin/pip" install --quiet opencv-python-headless; }      # films/steady.py
[ -x "$HERE/.venv3d/bin/python" ] && { "$HERE/.venv3d/bin/python" -c "import shapely" 2>/dev/null || "$HERE/.venv3d/bin/python" -m pip install --quiet shapely; }      # films/lib.py: clean letter outlines
if [ "$STAGE" = 1 ] && [ ! -d "$HERE/node_modules" ]; then echo "stage libraries: installing…"; (cd "$HERE" && npm ci --silent); fi
# the same MCP server the studio drives, registered for an MCP client that opens this folder (real paths: EffectCraft checks them)
python3 - "$HERE" "$EC_HOME/$NAME/bin/effectcraft-cli" <<'PY'
import json, os, sys
here, cli = sys.argv[1], sys.argv[2]; fd = os.path.join(here, 'footage')
roots = list(dict.fromkeys([here] + [os.path.realpath(os.path.join(fd, d)) for d in (os.listdir(fd) if os.path.isdir(fd) else [])]))
args = ['mcp', '--empty'] + [x for r in roots for x in ('--automation-read-root', r)] + ['--automation-write-root', os.path.join(here, 'out')]
json.dump({'mcpServers': {'effectcraft': {'command': cli, 'args': args}}}, open(os.path.join(here, '.mcp.json'), 'w'), indent=2)
PY
cd "$HERE" && python3 studio.py doctor
