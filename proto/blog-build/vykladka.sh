#!/bin/zsh
# Выкладка изменённых файлов на боевой evolutioncarservice.com (hoster.by) – только перечисленных.
# Использование из корня репо: proto/blog-build/vykladka.sh файл1 файл2 ...
# HTML: убирается noindex, /evolution-service-minsk/ → /. robots.txt, lead.php, admin/ не трогаем.
set -euo pipefail
cd "$(dirname "$0")/../.."
source ~/.config/hoster-by/dostup.env
KEY=~/.ssh/hoster_by_ed25519
ST=$(mktemp -d)
chmod 755 "$ST"   # mktemp даёт 700, rsync -a переносит права на корень сайта → 403 на весь сайт (авария 10.12)
for f in "$@"; do
  case "$f" in robots.txt|lead.php|admin/*|proto/*) echo "пропуск $f"; continue;; esac
  mkdir -p "$ST/$(dirname "$f")"
  if [[ "$f" == *.html || "$f" == *.xml ]]; then
    python3 - "$f" "$ST/$f" <<'PY'
import sys
s=open(sys.argv[1],encoding='utf-8').read()
s=s.replace('<meta name="robots" content="noindex, nofollow">\n','').replace('/evolution-service-minsk/','/')
assert 'noindex' not in s and 'evolution-service-minsk' not in s, sys.argv[1]
open(sys.argv[2],'w',encoding='utf-8').write(s)
PY
  else
    cp "$f" "$ST/$f"
  fi
done
rsync -az --stats -e "ssh -J claude-vps -i $KEY -o ConnectTimeout=30" "$ST/" "$SSH_LOGIN@$SSH_HOST:~/www/evolutioncarservice.com/" | grep -E "transferred|Total file size"
rm -rf "$ST"
code=$(ssh claude-vps "curl -s -o /dev/null -w %{http_code} https://evolutioncarservice.com/" 2>/dev/null)
[ "$code" = 200 ] || { echo "ГЛАВНАЯ ОТВЕЧАЕТ $code – АВАРИЯ"; exit 1; }
echo "главная 200"
