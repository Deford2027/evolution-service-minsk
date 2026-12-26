#!/bin/bash
# Пакет 1 на снимке боя: na-snimke.sh <снимок> <куда>. Бой не трогает.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd); P=$REPO/proto/model-build/partiya-2026-12-25.json
[ ! -e "$2" ] || { echo "папка $2 уже есть"; exit 1; }
cp -R "$1" "$2"; mkdir -p "$2/img/hero"
for n in $(python3 -c "import json,sys;print(*json.load(open(sys.argv[1])))" "$P"); do cp "$REPO/img/hero/model-$n.webp" "$2/img/hero/"; done
KOREN=$2 python3 -I "$REPO/proto/model-build/build.py" "$P" | tail -30
python3 -I "$REPO/proto/paket-1/sobrat.py" "$2"
python3 "$REPO/proto/skryto/skryt-kuzov.py" "$2" | tail -3
