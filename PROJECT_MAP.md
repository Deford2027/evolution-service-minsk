# Карта проекта – evolution-service-minsk

## Страницы (папки с `index.html`)
- `index.html` – главная; `about`, `contacts`, `prices`, `works`, `kak-proehat`, `privacy-policy`, `terms-of-use`, `404.html`.
- `services/` – 17 услуг: `maintenance`, `oil-change`, `diagnostics`, `pre-purchase-inspection`, `repair`, `electric-drive`, `brakes`, `suspension`, `air-conditioning`, `high-voltage-battery`, `software-update`, `russification`, `apps`, `sim-internet`, `pandora-alarm`, `parts`, `master-account` + `index.html`.
- `brands/` – 12 страниц марок. `blog/` – 8 записей. `sitemap/` – карта сайта.

## Скрипты и стили в корне
- `app.js` – поведение сайта: меню, маска телефона, согласие, отправка заявок, ленты, таб-бар, окно «Связаться», появление блоков. Приёмник заявок выбирается по домену: на `*.github.io` – сервис FirstVDS, иначе `/lead.php`.
- `analitika.js` – аналитика; `style.css` – общие стили, `stranicy.css` – стили внутренних страниц.
- `app.js` собирает «след» посетителя для админки заявок: источник первого захода, метки ссылки, последние 15 страниц, номер визита – хранится в браузере и уходит только вместе с заявкой.

## Не выкладывается на боевой (только GitHub)
- `kartochki/` – конструктор Zeekr 9X под заказ (`zeekr-9x/`, `calc.js`, `karta.js`, `karta.css`, `ev.css`, `hero-kino.css`, `cfg/`, `img/`).
- `proto/` – прототипы страниц и наборы виджетов (`vidzhety-*.json`, `varianty-strah.html`).
- `varianty/` – варианты блоков: `black-friday`, `marki`, `menu`, `menu-mega`.
- `otchety/` – отчёты по задачам (последние: `2026-11-20-logotipy-v-menyu`, `2026-11-20-otzyvy`, `2026-11-23-blog`, `2026-11-26-karty-kitay`).

## Прочее
- `vidzhety/` – `vidzhety.css`, `vidzhety.js`. `img/` – картинки. `robots.txt`, `sitemap.xml`, `.htaccess`, `.nojekyll`.

## Связанные проекты
- `../ev-minsk-hosting/deploy.sh` – выкладка на hoster.by. `../ev-minsk-admin-php` – приём заявок и админка. `../ev-minsk-seo` – генератор SEO. `../ev-minsk-blog` – генератор статей.
