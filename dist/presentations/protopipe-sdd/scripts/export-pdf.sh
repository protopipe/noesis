#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
./scripts/render.sh
python3 scripts/print_pitch.py
