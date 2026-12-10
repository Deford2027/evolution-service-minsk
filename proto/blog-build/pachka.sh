#!/bin/zsh
# Пачка статей: сборка → отметка в плане → коммит своих файлов → пуш → выкладка на боевой → проверка 200.
# Использование из корня репо: proto/blog-build/pachka.sh "сообщение коммита" slug1 slug2 ...
set -euo pipefail
cd "$(dirname "$0")/../.."
MSG=$1; shift; S=("$@")
python3 proto/blog-build/build.py "${S[@]}" | tail -1
for s in "${S[@]}"; do sed -i '' "s/^- \[ \] $s /- [в] $s /" proto/blog-build/plan-50.md; done
F=(blog/index.html sitemap.xml sitemap/index.html proto/blog-build/plan-50.md proto/blog-build/pachka.sh)
for s in "${S[@]}"; do F+=(blog/$s/index.html proto/blog-build/stati/$s.md proto/blog-build/stati/$s.json); done
git add "${F[@]}"
git commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q origin main
git log --oneline -1
D=(blog/index.html sitemap.xml sitemap/index.html); for s in "${S[@]}"; do D+=(blog/$s/index.html); done
proto/blog-build/vykladka.sh "${D[@]}" 2>&1 | grep -v "post-quantum\|store now\|openssh"
ssh claude-vps "B=https://evolutioncarservice.com; for s in ${S[*]}; do h=\$(curl -s \$B/blog/\$s/); img=\$(echo \"\$h\" | grep -o 'hero__img\" src=\"[^\"]*' | cut -d'\"' -f3); echo \"\$s \$(curl -s -o /dev/null -w '%{http_code}' \$B/blog/\$s/) ni=\$(echo \"\$h\"|grep -c noindex) img=\$(curl -s -o /dev/null -w '%{http_code}' \$B\$img)\"; done; echo \"карточек \$(curl -s \$B/blog/ | grep -o 'class=\"w-card bl-card\"' | wc -l)\"" 2>&1 | grep -v "post-quantum\|store now\|openssh"
