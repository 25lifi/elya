#!/usr/bin/env bash
# Packs the studio (code, brand profiles, shots, fonts, the brands' sounds and rendered sound kits; no footage, no renders, no installed tools) into the
# skill's kit, so a new session can restore it. Run after any change worth keeping: bash tools/pack-kit.sh
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; OUT="$HERE/skill/ad-film-studio/assets/clip-studio-kit.tgz"
mkdir -p "$(dirname "$OUT")"; cp "$HERE/docs/effectcraft.md" "$HERE/skill/ad-film-studio/references/effectcraft.md"
tar -C "$HERE" --exclude=./node_modules --exclude=./.venv --exclude=./.venv3d --exclude=./footage --exclude=./out --exclude=./deliver --exclude=./skill \
    --exclude=./.mcp.json --exclude=./models --exclude='__pycache__' -czf "$OUT" .
echo "kit: $(du -h "$OUT" | cut -f1) → $OUT"
