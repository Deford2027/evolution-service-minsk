# Evolution Car Service Минск – краткие правила сессии

Сайт техцентра (Минск, Машерова 15/4): обслуживание и ремонт китайских электромобилей и гибридов.
Статический сайт без сборщика – чистые HTML + CSS + vanilla JS.

## Где живёт
- Исходники: репо `Deford2027/evolution-service-minsk` (push через `github-deford`), ветка `main`. Показ на GitHub Pages: https://deford2027.github.io/evolution-service-minsk/ (noindex).
- Боевой сайт – hoster.by, домен evolutioncarservice.com. Выкладка **только** скриптом: `/root/projects/ev-minsk-hosting/deploy.sh test|prod`.
- Приём заявок и админка на боевом – отдельный проект `/root/projects/ev-minsk-admin-php` (PHP, кладётся сверху при выкладке). На Pages заявки уходят на старый сервис FirstVDS.

## Правила
- Хостинг общий с evolutioncar.by – трогать только свою папку.
- `proto/`, `varianty/`, `otchety/`, `kartochki/` на хостинг не выкладываются (исключены в deploy.sh) – живут только на GitHub.
- На тесте индексация закрыта, на боевом скрипт сам снимает noindex и пишет свой `robots.txt`. Проверки в скрипте падают, если остались ссылки на `/evolution-service-minsk/` или забытый noindex.
- Тексты условий, цен и обещаний – дословно как согласовано, не выдумывать.
- Тире только короткое «–». После крупной задачи – отчёт в `otchety/` (ссылка GitHub Pages).

## Структура и состояние
- `PROJECT_MAP.md` – где что лежит. `PROJECT_STATE.md` – срез и открытое.
