cd "$(dirname "$(readlink -f "$0")")" && ../../../demos3d/node_modules/.bin/rolldown -c ../bundle.config.mjs 2>&1 | tail -6
