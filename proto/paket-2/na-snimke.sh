#!/bin/bash
# Пакет 2 на снимке боя: na-snimke.sh <снимок> <куда>. Бой не трогает.
set -euo pipefail
cp -R "$1" "$2"; python3 -I "$(cd "$(dirname "$0")" && pwd)/sobrat.py" "$2"
