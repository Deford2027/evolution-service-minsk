#!/bin/bash
# Отзывы А2 на снимке боя: запускать через proto/vykladka-snimok.sh otzyvy proto/otzyvy/na-snimke.sh [boy]
set -euo pipefail
T=$(cd "$(dirname "$0")" && pwd); cp -R "$1" "$2"; python3 -I "$T/sobrat.py" "$2"
