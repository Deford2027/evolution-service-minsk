#!/bin/bash
# Всё, что ждёт боя, одним заходом: na-snimke-vse.sh <снимок> <куда>. Бой не трогает; запускать через vykladka-snimok.sh.
# Порядок важен: стекло до хабов (карточка услуги) и после них (ссылки на новые марки).
set -euo pipefail
T=$(cd "$(dirname "$0")" && pwd); cp -R "$1" "$2"
for x in paket-2 steklo paket-3 steklo paket-4; do python3 -I "$T/$x/sobrat.py" "$2"; done
