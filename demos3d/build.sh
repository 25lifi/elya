#!/bin/sh
# Build every 3D demo into ../site/demos/<name>/ and the main site's motion layer (shared bundles in ../site/demos/_app/).
cd "$(dirname "$0")" && rm -rf ../site/demos/_app && npx vite build "$@" && python3 licenses.py
