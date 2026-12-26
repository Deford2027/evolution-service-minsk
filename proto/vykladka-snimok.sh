#!/bin/bash
# Общая выкладка в бой от свежего снимка боевого (26.12.2026): в репо лежит то, что в бой ещё не разрешено, поэтому html из репо напрямую не везём.
#   vykladka-snimok.sh <метка> <скрипт сборки>        – проба: снять бой, собрать, проверить, показать список. Бой не меняется.
#   vykladka-snimok.sh <метка> <скрипт сборки> boy    – то же и выкладка. Только после «да» Артёма.
# Скрипт сборки получает: <снимок> <новая папка>. Собранное остаётся в ~/.cache/ev-minsk/<метка>/nov.
set -euo pipefail
TUT=$(cd "$(dirname "$0")" && pwd); M=$1; SB=$2; source ~/.config/hoster-by/dostup.env
KEY=~/.ssh/hoster_by_ed25519; T="$SSH_LOGIN@$SSH_HOST"; BOY=www/evolutioncarservice.com
SOK=/tmp/evs-$$.sok      # одно подключение на всё: hoster.by закрывает адрес за частые запросы (26.12.2026)
RSH="ssh -J claude-vps -i $KEY -o LogLevel=ERROR -o ConnectTimeout=25 -o ServerAliveInterval=15 -o ControlMaster=auto -o ControlPath=$SOK -o ControlPersist=900"
trap '$RSH -O exit "$T" 2>/dev/null || true' EXIT; D=~/.cache/ev-minsk/$M; rm -rf "$D"; mkdir -p "$D/live"
rsync -rlz --include='*/' --include='*.html' --include='*.css' --include='/app.js' --include='/analitika.js' --include='/sitemap.xml' --exclude='/admin/**' --exclude='*' --prune-empty-dirs -e "$RSH" "$T:$BOY/" "$D/live/"
$RSH "$T" "cd $BOY && find . -type f -not -path './admin/*' -not -name '*.php' | sed 's#^\./##' | grep -v ' '" > "$D/fayly.txt"
[ -f "$D/live/services/pre-purchase-inspection/index.html" ] || { echo "СТОП: в бою ещё нет двух услуг чата «Кузовной ремонт», сначала едут они"; exit 1; }
bash "$SB" "$D/live" "$D/nov"
python3 -I "$TUT/paket-1/proverka.py" "$D/nov" "$D/live" "$D/fayly.txt"
(cd "$D" && { diff -rq live nov || true; } | sed -nE 's#^Files live/(.*) and .*#\1#p; s#^Only in nov/?([^:]*): (.*)#\1/\2#p' | sed 's#^/##' | while read -r f; do [ -d "nov/$f" ] && (cd nov && find "$f" -type f) || echo "$f"; done | sort -u > spisok.txt)
if grep -vE '\.(html|css|webp|js)$|^sitemap\.xml$' "$D/spisok.txt"; then echo "СТОП: в списке лишние файлы"; exit 1; fi
if grep -E '(^|/)(admin|kartochki|proto)/|robots.txt|\.php' "$D/spisok.txt"; then echo "СТОП: запретные файлы"; exit 1; fi
echo "поедет файлов: $(wc -l < "$D/spisok.txt")"; sed -E 's#/.*##' "$D/spisok.txt" | sort | uniq -c
[ "${3:-}" = boy ] || { echo "Проба. Бой не тронут."; exit 0; }
python3 ~/.claude/shablony/zashchita-boy.py "$D/nov"
DATA=$(date +%Y%m%d-%H%M)
rsync -z -e "$RSH" "$D/spisok.txt" "$T:evo-minsk/spisok-$M-$DATA.txt"
$RSH "$T" "cd ~/$BOY && tar czf ~/evo-minsk/bak-$M-$DATA.tgz --ignore-failed-read -T ~/evo-minsk/spisok-$M-$DATA.txt 2>/dev/null; ls -la ~/evo-minsk/bak-$M-$DATA.tgz"
rsync -rlzc --no-perms --stats --files-from="$D/spisok.txt" -e "$RSH" "$D/nov/" "$T:$BOY/" | grep -E 'transferred|total size'
# сверка суммами на сервере тем же подключением
(cd "$D/nov" && tr '\n' '\0' < ../spisok.txt | xargs -0 md5 -r) | awk '{h=$1; sub(/^[^ ]+ /,""); print h"  "$0}' > "$D/summy.txt"
$RSH "$T" "cd ~/$BOY && md5sum -c --quiet - && echo 'СВЕРКА: совпало файлов: $(wc -l < "$D/summy.txt" | tr -d ' ')'; stat -c 'права корня %a' ." < "$D/summy.txt"
echo "Выложено. Копия прежнего: ~/evo-minsk/bak-$M-$DATA.tgz. Дальше: проверка адресов, IndexNow, zashchita-boy.py --posle."
