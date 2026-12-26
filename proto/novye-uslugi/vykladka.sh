#!/bin/bash
# Две новые услуги + блок «Диагностика авто» на боевой evolutioncarservice.com.
#   vykladka.sh          – проба: снять свежую копию боя, собрать, проверить, показать, что поедет. Бой не меняется.
#   vykladka.sh boy      – то же и выкладка. ТОЛЬКО после «да» Артёма.
# Правим копию боя, а не репо: в репо лежат страницы моделей, которые в бой ещё не разрешены.
set -euo pipefail
TUT=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$TUT/../.." && pwd); source ~/.config/hoster-by/dostup.env
KEY=~/.ssh/hoster_by_ed25519; T="$SSH_LOGIN@$SSH_HOST"; BOY=www/evolutioncarservice.com
RSH="ssh -J claude-vps -i $KEY -o LogLevel=ERROR"; D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
mkdir "$D/live"
rsync -rlz --include='*/' --include='*.html' --include='*.css' --include='/app.js' --include='/analitika.js' --include='/sitemap.xml' --exclude='/admin/**' --exclude='*' --prune-empty-dirs -e "$RSH" "$T:$BOY/" "$D/live/"
cp -R "$D/live" "$D/nov"; python3 "$TUT/sborka.py" "$D/nov"; mkdir -p "$D/nov/img"; cp "$REPO/img/diagnostika-avto.webp" "$D/nov/img/"
python3 "$TUT/proverka.py" "$D/nov" "$REPO"
! grep -rlE '/evolution-service-minsk/|content="noindex' "$D/nov" --include='*.html' --include='*.js' | grep -v '404.html' || { echo "СТОП: префикс Pages или noindex"; exit 1; }
(cd "$D" && { diff -rq live nov || true; } | sed -nE 's#^Files live/(.*) and .*#\1#p; s#^Only in nov/?([^:]*): (.*)#\1/\2#p' | sed 's#^/##' | while read -r f; do [ -d "nov/$f" ] && (cd nov && find "$f" -type f) || echo "$f"; done | sort -u > spisok.txt)
echo "поедет файлов: $(wc -l < "$D/spisok.txt")"; grep -E 'electric-drive|pre-purchase|app.js|img/' "$D/spisok.txt"
[ "${1:-}" = boy ] || { echo "Проба. Бой не тронут."; exit 0; }
python3 ~/.claude/shablony/zashchita-boy.py "$D/nov"
DATA=$(date +%Y%m%d-%H%M)
rsync -z -e "$RSH" "$D/spisok.txt" "$T:evo-minsk/spisok-uslugi-$DATA.txt"
$RSH "$T" "cd ~/$BOY && tar czf ~/evo-minsk/bak-uslugi-$DATA.tgz --ignore-failed-read -T ~/evo-minsk/spisok-uslugi-$DATA.txt 2>/dev/null; ls -la ~/evo-minsk/bak-uslugi-$DATA.tgz"
rsync -rlzc --no-perms --stats --files-from="$D/spisok.txt" -e "$RSH" "$D/nov/" "$T:$BOY/"
echo "Выложено. Копия прежнего: ~/evo-minsk/bak-uslugi-$DATA.tgz. Дальше: проверка адресов, IndexNow, zashchita-boy.py --posle."
