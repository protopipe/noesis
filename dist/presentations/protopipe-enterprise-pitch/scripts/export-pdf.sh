#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$project_root"

export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp/quarto-cache}"

./scripts/render.sh

python3 scripts/print_pitch.py "${1:-$project_root/_site/protopipe-enterprise-pitch.pdf}"
