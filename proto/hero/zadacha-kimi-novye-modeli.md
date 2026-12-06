# Задание Kimi: фото первых экранов новых страниц «Ремонт и ТО <марка модель>» – evolutioncarservice.com (Минск)

Составлено 06.12.2026 по спросу Вордстата в Минске. Источник списка: `~/Sites/evolution-service-minsk/docs/spros/2026-12-06-kitay-vse-modeli/` (tablica.json, kitay-spros.xlsx). Разбор спроса: https://tema-mail.github.io/razbory/kitay-gibridy-spros-ee683a54/

## Что сделать

На сайте появятся страницы «Ремонт и ТО <марка модель>» для китайских электромобилей и гибридов, которых на сайте ещё нет. Для каждой нужно одно фото первого экрана: **эта марка и модель в нашем цехе + мастер делает ТО или ремонт**.

- Китайских моделей со спросом: 227 (волна 1 – 9, волна 2 – 55, волна 3 – 163).
- Новых марок с моделями волн 1–2: 16 – им ещё и фото страницы марки (машина без людей, как у существующих `brand-*`).
- Начать с волны 1 и хабов Leapmotor и Hongqi. Дальше по порядку таблиц.

## Где работать

Репо `~/Sites/evolution-service-minsk-deford` (GitHub Deford2027/evolution-service-minsk). Канон кадра и техника – `ZADACHA-FOTO.md` в корне репо, разделы 2, 3, 8, 10, 11, 14. Прочитать до первой картинки. Система генерации – `proto/hero/`:

- `cars.json` – реестр машин и образцов (реальное фото модели с Wikimedia Commons, свободная лицензия);
- `refs.py` – ищет образец на Commons, Codex выбирает кадр спереди-сбоку;
- `gen.py` – генерирует кадр от образца (`codex exec -i`) и проверяет судьёй Codex Sol, до 3 попыток, сохраняет WebP в `img/hero/`.

В рабочей копии репо лежат чужие незакоммиченные файлы (23 шт., другой чат). Их не трогать, не коммитить и не откатывать.

## Главные правила (от Артёма, не нарушать)

1. **Машина настоящая.** Каждую машину генерировать только от реального фото этой марки и модели (образец). По текстовому описанию не рисовать: получаются выдуманные машины. Нет образца – модель не рисовать, внести её в список «нет образца» для Артёма.
2. **Проверяет система, не Артём.** Судья сверяет кадр с образцом: силуэт, фары, бампер, окна, диски, зеркала. Порог – 8 из 10. После трёх провалов файл не сохранять, модель – в список «не прошла».
3. **Канон кадра из ZADACHA-FOTO.md §2:** тёмный лофт-цех, красный кирпич, синие подъёмники. Машина и мастер справа, **левая треть пустая и тёмная** (там заголовок). Мастер – европеец, светлая кожа (`white European male mechanic`), чёрная форма, лица разные.
4. **Ничего читаемого:** ни текста, ни цифр, ни шильдиков, ни логотипов, ни иероглифов. Номерной знак пустой или белая плашка без символов.
5. **Руки, головы, двери:** пять пальцев, голова на месте, двери открываются в правильную сторону, руль слева. Брак – перегенерировать.
6. **Формат:** WebP 1672 × 941, `-q 85`, вес 110–175 КБ, папка `img/hero/`, имя – из колонки «Файл».
7. **На сайт не ставить.** Новые webp только локально, без `apply.py`, без коммита и пуша картинок: Артём сначала смотрит (правило с 01.12.2026). Коммитить можно только правки `proto/hero/` (cars.json, gen.py) – отдельным коммитом по-русски.
8. Генерация строго по одной, без параллели, пачками до 10. Запуск отвязанно (nohup), прогресс – по строкам OK / FAIL в `.genimg/gen/run.log`. Codex – только через подписку ChatGPT (`codex login status` → «Logged in using ChatGPT»), платные API-ключи не использовать.

## Как сделать

1. **Добавить модели в `cars.json`.** По строке на модель: `brand` и `slug` – из имени файла (`model-<brand>-<slug>.webp`), `name` – из колонки «Машина», `queries` – из колонки «Искать образец» (можно добавить другие написания: старое имя, экспортное имя). Для новых марок дописать `brand_default` – модель из таблицы хабов.
2. **Образцы:** `python3 -I proto/hero/refs.py <brand-slug> ...`, потом `refs.py --sheet`. Посмотреть сетку самому: на образце та же модель и то же поколение, целиком, спереди-сбоку. Мимо – заменить. На Commons нет – искать в другой свободной лицензии; не нашёл – в список «нет образца».
3. **Новая цель в `gen.py`.** Сейчас `model-<brand>-<slug>` рисует машину без людей. Для этих страниц нужна услуга: добавить цель `servis-<brand>-<slug>` – та же машина из `cars.json`, сцена с мастером. Действие брать по кругу из списков `maintenance` и `repair` в `SERVICES`, внешность мастера – из `LOOKS`, чтобы соседние кадры не повторялись. Сохранять в `img/hero/model-<brand>-<slug>.webp` (имя страницы модели). Хабы новых марок – существующей целью `brand-<brand>`.
4. **Генерация пачками до 10:** `python3 -I proto/hero/gen.py servis-leapmotor-c11 servis-hongqi-e-qm5 brand-leapmotor ...` (список целей передавать через bash: zsh не делит строку на слова).
5. **Посмотреть все кадры глазами** контактным листом (образец | результат), не выборочно: пункты 3–5 правил. Брак – перезапустить цель.
6. **Отчёт Артёму после каждой волны:** контактный лист образец | результат, сколько прошло, список «нет образца» и «не прошла», сколько осталось.

## Хабы новых марок (фото страницы марки, без людей)

| № | Марка | Файл | Машина по умолчанию (`brand-slug` в cars.json) |
|---|---|---|---|
| 1 | Hongqi | `brand-hongqi.webp` | Hongqi E-QM5 (`hongqi-e-qm5`) |
| 2 | Leapmotor | `brand-leapmotor.webp` | Leapmotor C11 (`leapmotor-c11`) |
| 3 | GAC Aion | `brand-gac-aion.webp` | GAC Aion Y (`gac-aion-y`) |
| 4 | GAC Trumpchi | `brand-gac-trumpchi.webp` | GAC Trumpchi GS8 (`gac-trumpchi-gs8`) |
| 5 | Xpeng | `brand-xpeng.webp` | Xpeng P7 (`xpeng-p7`) |
| 6 | MG | `brand-mg.webp` | MG4 (`mg-mg4`) |
| 7 | Rox | `brand-rox.webp` | Rox 01 (`rox-01`) |
| 8 | Lynk & Co | `brand-lynk-co.webp` | Lynk & Co 900 (`lynk-co-900`) |
| 9 | Evolute | `brand-evolute.webp` | Evolute i-Space (`evolute-i-space`) |
| 10 | Arcfox | `brand-arcfox.webp` | Arcfox T1 (`arcfox-t1`) |
| 11 | Yangwang | `brand-yangwang.webp` | Yangwang U9 (`yangwang-u9`) |
| 12 | Weltmeister | `brand-weltmeister.webp` | Weltmeister EX5 (`weltmeister-ex5`) |
| 13 | Tank | `brand-tank.webp` | Tank 400 Hi4-T (`tank-400`) |
| 14 | Denza | `brand-denza.webp` | Denza N8 (`denza-n8`) |
| 15 | AITO | `brand-aito.webp` | AITO Seres 5 (`aito-seres-5`) |
| 16 | Chery | `brand-chery.webp` | Chery QQ Ice Cream (`chery-qq-ice-cream`) |

## Модели (фото страницы «Ремонт и ТО <марка модель>»)

«Марка на сайте»: есть – страница марки уже есть, в `cars.json` есть её другие модели; новая – марки на сайте нет, образцы с нуля. «Есть бензиновая версия» – рисовать гибрид: внешне обычно не отличается, если отличается – брать образец гибрида.

### Волна 1 – рисовать первыми (9)

| № | Машина | Файл | Искать образец на Commons | Тип | Спрос/мес | Марка на сайте |
|---|---|---|---|---|---|---|
| 1 | Dongfeng Mage | `model-dongfeng-mage.webp` | Dongfeng Mage | гибрид, есть бензиновая версия | 683 | есть |
| 2 | Geely Boyue L | `model-geely-boyue-l.webp` | Geely Boyue L | гибрид, есть бензиновая версия | 436 | есть |
| 3 | Hongqi E-QM5 | `model-hongqi-e-qm5.webp` | Hongqi E-QM5 | электро | 423 | новая |
| 4 | BYD Dolphin | `model-byd-dolphin.webp` | BYD Dolphin | электро | 400 | есть |
| 5 | Zeekr 8X | `model-zeekr-8x.webp` | Zeekr 8X | гибрид | 378 | есть |
| 6 | Changan UNI-V iDD | `model-changan-uni-v.webp` | Changan UNI-V iDD | гибрид, есть бензиновая версия | 358 | есть |
| 7 | FAW Bestune Xiaoma | `model-faw-xiaoma.webp` | Bestune Xiaoma | электро | 349 | есть |
| 8 | Zeekr 9X | `model-zeekr-9x.webp` | Zeekr 9X | гибрид | 303 | есть |
| 9 | Leapmotor C11 | `model-leapmotor-c11.webp` | Leapmotor C11 | электро и гибрид | 75 (ремонт и ТО 23) | новая |

### Волна 2 – следом (55)

| № | Машина | Файл | Искать образец на Commons | Тип | Спрос/мес | Марка на сайте |
|---|---|---|---|---|---|---|
| 1 | Zeekr 7X | `model-zeekr-7x.webp` | Zeekr 7X | электро | 255 | есть |
| 2 | Deepal G318 | `model-deepal-g318.webp` | Deepal G318 | гибрид | 235 | есть |
| 3 | Voyah Courage | `model-voyah-courage.webp` | Voyah Courage | электро | 233 | есть |
| 4 | GAC Aion Y | `model-gac-aion-y.webp` | GAC Aion Y | электро | 221 | новая |
| 5 | BYD Seal | `model-byd-seal.webp` | BYD Seal | электро и гибрид | 201 | есть |
| 6 | Leapmotor A10 | `model-leapmotor-a10.webp` | Leapmotor A10 | электро | 178 | новая |
| 7 | GAC Trumpchi GS8 | `model-gac-trumpchi-gs8.webp` | GAC Trumpchi GS8 | гибрид, есть бензиновая версия | 154 | новая |
| 8 | Zeekr 007 | `model-zeekr-007.webp` | Zeekr 007 | электро | 151 | есть |
| 9 | Changan Qiyuan A05 | `model-changan-qiyuan-a05.webp` | Changan Qiyuan A05 | электро и гибрид | 148 | есть |
| 10 | Leapmotor C16 | `model-leapmotor-c16.webp` | Leapmotor C16 | электро и гибрид | 141 | новая |
| 11 | Changan UNI-Z iDD | `model-changan-uni-z.webp` | Changan UNI-Z iDD | гибрид, есть бензиновая версия | 133 | есть |
| 12 | Changan UNI-K iDD | `model-changan-uni-k.webp` | Changan UNI-K iDD | гибрид, есть бензиновая версия | 132 | есть |
| 13 | GAC Trumpchi M8 | `model-gac-trumpchi-m8.webp` | GAC Trumpchi M8 | гибрид, есть бензиновая версия | 131 | новая |
| 14 | Geely Galaxy M7 | `model-geely-galaxy-m7.webp` | Geely Galaxy M7 | гибрид | 129 | есть |
| 15 | Changan Qiyuan Q07 | `model-changan-qiyuan-q07.webp` | Changan Qiyuan Q07 | электро и гибрид | 129 | есть |
| 16 | BYD Destroyer 05 | `model-byd-destroyer-05.webp` | BYD Destroyer 05 | гибрид | 128 | есть |
| 17 | Xiaomi SU7 | `model-xiaomi-su7.webp` | Xiaomi SU7 | электро | 118 | есть |
| 18 | BYD Han L | `model-byd-han-l.webp` | BYD Han L | электро и гибрид | 116 | есть |
| 19 | Xpeng P7 | `model-xpeng-p7.webp` | Xpeng P7 | электро | 115 | новая |
| 20 | BYD Seagull | `model-byd-seagull.webp` | BYD Seagull | электро | 114 | есть |
| 21 | Geely Galaxy Starshine 6 | `model-geely-galaxy-starshine-6.webp` | Geely Galaxy Starshine 6 | гибрид | 112 | есть |
| 22 | Xpeng G9 | `model-xpeng-g9.webp` | Xpeng G9 | электро | 112 | новая |
| 23 | Dongfeng Aeolus L7 | `model-dongfeng-aeolus-l7.webp` | Dongfeng Aeolus L7 | гибрид, есть бензиновая версия | 107 | есть |
| 24 | MG4 | `model-mg-mg4.webp` | MG4 | электро | 106 | новая |
| 25 | Rox 01 | `model-rox-01.webp` | Rox 01 | гибрид | 105 | новая |
| 26 | Changan Qiyuan A06 | `model-changan-qiyuan-a06.webp` | Changan Qiyuan A06 | электро и гибрид | 104 | есть |
| 27 | Lynk & Co 900 | `model-lynk-co-900.webp` | Lynk & Co 900 | гибрид | 100 | новая |
| 28 | Evolute i-Space | `model-evolute-i-space.webp` | Evolute i-Space | гибрид | 98 | новая |
| 29 | Leapmotor C01 | `model-leapmotor-c01.webp` | Leapmotor C01 | электро и гибрид | 97 | новая |
| 30 | Arcfox T1 | `model-arcfox-t1.webp` | Arcfox T1 | электро | 96 | новая |
| 31 | GAC Aion V | `model-gac-aion-v.webp` | GAC Aion V | электро | 95 | новая |
| 32 | Yangwang U9 | `model-yangwang-u9.webp` | Yangwang U9 | электро | 92 | новая |
| 33 | Dongfeng eπ 008 | `model-dongfeng-ep-008.webp` | Dongfeng eπ 008 | электро и гибрид | 91 | есть |
| 34 | Weltmeister EX5 | `model-weltmeister-ex5.webp` | Weltmeister EX5 | электро | 89 | новая |
| 35 | Geely Galaxy M9 | `model-geely-galaxy-m9.webp` | Geely Galaxy M9 | гибрид | 85 | есть |
| 36 | Changan Qiyuan A07 | `model-changan-qiyuan-a07.webp` | Changan Qiyuan A07 | электро и гибрид | 84 | есть |
| 37 | Leapmotor C10 | `model-leapmotor-c10.webp` | Leapmotor C10 | электро и гибрид | 81 | новая |
| 38 | Xpeng Mona M03 | `model-xpeng-mona-m03.webp` | Xpeng Mona M03 | электро | 80 | новая |
| 39 | Tank 400 Hi4-T | `model-tank-400.webp` | Tank 400 Hi4-T | гибрид | 80 | новая |
| 40 | Li Auto i6 | `model-lixiang-i6.webp` | Li Auto i6 | электро | 78 | есть |
| 41 | Voyah Taishan | `model-voyah-taishan.webp` | Voyah Taishan | гибрид | 76 | есть |
| 42 | Leapmotor T03 | `model-leapmotor-t03.webp` | Leapmotor T03 | электро | 74 | новая |
| 43 | GAC Trumpchi S7 | `model-gac-trumpchi-s7.webp` | GAC Trumpchi S7 | гибрид, есть бензиновая версия | 74 | новая |
| 44 | Denza N8 | `model-denza-n8.webp` | Denza N8 | гибрид | 73 | новая |
| 45 | Tank 700 Hi4-T | `model-tank-700.webp` | Tank 700 Hi4-T | гибрид | 71 | новая |
| 46 | Evolute i-Joy | `model-evolute-i-joy.webp` | Evolute i-Joy | электро | 67 | новая |
| 47 | AITO Seres 5 | `model-aito-seres-5.webp` | AITO Seres 5 | гибрид | 66 | новая |
| 48 | Geely Galaxy Cruiser | `model-geely-galaxy-cruiser.webp` | Geely Galaxy Cruiser | гибрид | 64 | есть |
| 49 | Lynk & Co 08 | `model-lynk-co-08.webp` | Lynk & Co 08 | гибрид | 63 | новая |
| 50 | Deepal S09 | `model-deepal-s09.webp` | Deepal S09 | гибрид | 63 | есть |
| 51 | Geely Galaxy L7 | `model-geely-galaxy-l7.webp` | Geely Galaxy L7 | гибрид | 62 | есть |
| 52 | Geely Galaxy E8 | `model-geely-galaxy-e8.webp` | Geely Galaxy E8 | электро | 62 | есть |
| 53 | BYD Tang L | `model-byd-tang-l.webp` | BYD Tang L | электро и гибрид | 58 | есть |
| 54 | Geely Galaxy Starshine 7 | `model-geely-galaxy-starshine-7.webp` | Geely Galaxy Starshine 7 | гибрид | 57 | есть |
| 55 | Chery QQ Ice Cream | `model-chery-qq-ice-cream.webp` | Chery QQ Ice Cream | электро | 55 | новая |

### Волна 3 – потом (163)

| № | Машина | Файл | Искать образец на Commons | Тип | Спрос/мес | Марка на сайте |
|---|---|---|---|---|---|---|
| 1 | Voyah Passion | `model-voyah-passion.webp` | Voyah Passion | электро и гибрид | 49 | есть |
| 2 | Luxeed R7 | `model-luxeed-r7.webp` | Luxeed R7 | электро | 49 | новая |
| 3 | Geely Galaxy Starshine 8 | `model-geely-galaxy-starshine-8.webp` | Geely Galaxy Starshine 8 | гибрид | 48 | есть |
| 4 | iCar 03 | `model-icar-03.webp` | iCar 03 | электро | 48 | новая |
| 5 | Exeed Exlantix ET | `model-exeed-exlantix-et.webp` | Exeed Exlantix ET | электро и гибрид | 48 | новая |
| 6 | Dongfeng Forthing S7 | `model-dongfeng-forthing-s7.webp` | Dongfeng Forthing S7 | электро | 47 | есть |
| 7 | Lynk & Co 09 EM-P | `model-lynk-co-09.webp` | Lynk & Co 09 EM-P | гибрид, есть бензиновая версия | 46 | новая |
| 8 | BYD Song Pro | `model-byd-song-pro.webp` | BYD Song Pro | электро и гибрид | 45 | есть |
| 9 | BYD Qin L | `model-byd-qin-l.webp` | BYD Qin L | электро и гибрид | 45 | есть |
| 10 | Xpeng G6 | `model-xpeng-g6.webp` | Xpeng G6 | электро | 45 | новая |
| 11 | M-Hero 917 | `model-m-hero-917.webp` | M-Hero 917 | электро и гибрид | 44 | новая |
| 12 | Xiaomi SU7 Ultra | `model-xiaomi-su7-ultra.webp` | Xiaomi SU7 Ultra | электро | 43 | есть |
| 13 | AITO M5 | `model-aito-m5.webp` | AITO M5 | электро и гибрид | 40 | новая |
| 14 | BYD Seal 06 | `model-byd-seal-06.webp` | BYD Seal 06 | электро и гибрид | 38 | есть |
| 15 | Avatr 12 | `model-avatr-12.webp` | Avatr 12 | электро и гибрид | 38 | есть |
| 16 | Ora Good Cat | `model-ora-good-cat.webp` | Ora Good Cat | электро | 38 | новая |
| 17 | Dongfeng Nammi 06 | `model-dongfeng-nammi-06.webp` | Dongfeng Nammi 06 | электро | 38 | есть |
| 18 | Dongfeng eπ 007 | `model-dongfeng-ep-007.webp` | Dongfeng eπ 007 | электро и гибрид | 36 | есть |
| 19 | Li Auto i8 | `model-lixiang-i8.webp` | Li Auto i8 | электро | 34 | есть |
| 20 | Leapmotor B10 | `model-leapmotor-b10.webp` | Leapmotor B10 | электро и гибрид | 34 | новая |
| 21 | Geely Geometry E | `model-geely-geometry-e.webp` | Geely Geometry E | электро | 33 | есть |
| 22 | Lynk & Co 06 EM-P | `model-lynk-co-06.webp` | Lynk & Co 06 EM-P | гибрид, есть бензиновая версия | 29 | новая |
| 23 | Fangchengbao Bao 5 | `model-fangchengbao-bao-5.webp` | Fangchengbao Bao 5 | гибрид | 28 | новая |
| 24 | AITO M9 | `model-aito-m9.webp` | AITO M9 | электро и гибрид | 28 | новая |
| 25 | Deepal SL03 | `model-deepal-sl03.webp` | Deepal SL03 | электро и гибрид | 28 | есть |
| 26 | Geely Geometry C | `model-geely-geometry-c.webp` | Geely Geometry C | электро | 26 | есть |
| 27 | Wuling Hongguang Mini EV | `model-wuling-hongguang-mini-ev.webp` | Wuling Hongguang Mini EV | электро | 26 | новая |
| 28 | Yangwang U8 | `model-yangwang-u8.webp` | Yangwang U8 | гибрид | 24 | новая |
| 29 | AITO M8 | `model-aito-m8.webp` | AITO M8 | электро и гибрид | 24 | новая |
| 30 | Omoda 7 | `model-omoda-jaecoo-omoda-7.webp` | Omoda 7 | гибрид, есть бензиновая версия | 24 | новая |
| 31 | Wuling Starlight | `model-wuling-starlight.webp` | Wuling Starlight | электро и гибрид | 23 | новая |
| 32 | Denza N9 | `model-denza-n9.webp` | Denza N9 | гибрид | 22 | новая |
| 33 | AITO M7 | `model-aito-m7.webp` | AITO M7 | электро и гибрид | 22 | новая |
| 34 | BYD Yuan Pro | `model-byd-yuan-pro.webp` | BYD Yuan Pro | электро | 21 | есть |
| 35 | BYD Sealion 07 | `model-byd-sealion-07.webp` | BYD Sealion 07 | электро | 21 | есть |
| 36 | Exeed RX | `model-exeed-rx.webp` | Exeed RX | гибрид | 21 | новая |
| 37 | HiPhi X | `model-hiphi-x.webp` | HiPhi X | электро | 21 | новая |
| 38 | BYD Shark | `model-byd-shark.webp` | BYD Shark | гибрид | 20 | есть |
| 39 | Deepal L07 | `model-deepal-l07.webp` | Deepal L07 | электро и гибрид | 20 | есть |
| 40 | Denza Z9 | `model-denza-z9.webp` | Denza Z9 | электро и гибрид | 19 | новая |
| 41 | iCar V27 | `model-icar-v27.webp` | iCar V27 | электро и гибрид | 19 | новая |
| 42 | Arcfox Alpha S5 | `model-arcfox-alpha-s5.webp` | Arcfox Alpha S5 | электро | 19 | новая |
| 43 | Geely Panda Mini | `model-geely-panda-mini.webp` | Geely Panda Mini | электро | 18 | есть |
| 44 | GAC Aion S | `model-gac-aion-s.webp` | GAC Aion S | электро | 18 | новая |
| 45 | Hongqi E-HS9 | `model-hongqi-e-hs9.webp` | Hongqi E-HS9 | электро | 18 | новая |
| 46 | Evolute i-Pro | `model-evolute-i-pro.webp` | Evolute i-Pro | электро | 18 | новая |
| 47 | Denza N7 | `model-denza-n7.webp` | Denza N7 | электро | 17 | новая |
| 48 | Avatr 06 | `model-avatr-06.webp` | Avatr 06 | электро и гибрид | 17 | есть |
| 49 | Lynk & Co 07 EM-P | `model-lynk-co-07.webp` | Lynk & Co 07 EM-P | гибрид | 16 | новая |
| 50 | Denza D9 | `model-denza-d9.webp` | Denza D9 | электро и гибрид | 15 | новая |
| 51 | Geely Emgrand L Hi·X | `model-geely-emgrand-l-hi-x.webp` | Geely Emgrand L Hi·X | гибрид, есть бензиновая версия | 15 | есть |
| 52 | BYD Seal 06 GT | `model-byd-seal-06-gt.webp` | BYD Seal 06 GT | электро | 14 | есть |
| 53 | BYD Sealion 05 | `model-byd-sealion-05.webp` | BYD Sealion 05 | электро и гибрид | 14 | есть |
| 54 | Geely Galaxy A7 | `model-geely-galaxy-a7.webp` | Geely Galaxy A7 | гибрид | 13 | есть |
| 55 | Zeekr 001 FR | `model-zeekr-001-fr.webp` | Zeekr 001 FR | электро | 13 | есть |
| 56 | Arcfox Alpha T5 | `model-arcfox-alpha-t5.webp` | Arcfox Alpha T5 | электро | 13 | новая |
| 57 | BYD Sealion 08 | `model-byd-sealion-08.webp` | BYD Sealion 08 | электро и гибрид | 12 | есть |
| 58 | Fangchengbao Bao 8 | `model-fangchengbao-bao-8.webp` | Fangchengbao Bao 8 | гибрид | 12 | новая |
| 59 | Fangchengbao Tai 3 | `model-fangchengbao-tai-3.webp` | Fangchengbao Tai 3 | электро | 12 | новая |
| 60 | MG Cyberster | `model-mg-cyberster.webp` | MG Cyberster | электро | 12 | новая |
| 61 | HiPhi Z | `model-hiphi-z.webp` | HiPhi Z | электро | 12 | новая |
| 62 | Moskvich 3e | `model-moskvich-3e.webp` | Moskvich 3e | электро | 12 | новая |
| 63 | BYD Seal 07 | `model-byd-seal-07.webp` | BYD Seal 07 | электро | 11 | есть |
| 64 | Haval Xiaolong Max | `model-haval-xiaolong-max.webp` | Haval Xiaolong Max | гибрид | 11 | новая |
| 65 | Dongfeng EX1 | `model-dongfeng-ex1.webp` | Dongfeng EX1 | электро | 11 | есть |
| 66 | Evolute i-Sky | `model-evolute-i-sky.webp` | Evolute i-Sky | электро | 11 | новая |
| 67 | Denza Z9 GT | `model-denza-z9-gt.webp` | Denza Z9 GT | электро и гибрид | 10 | новая |
| 68 | Changan Qiyuan E07 | `model-changan-qiyuan-e07.webp` | Changan Qiyuan E07 | электро и гибрид | 10 | есть |
| 69 | FAW Bestune Yueyi 07 | `model-faw-yueyi-07.webp` | Bestune Yueyi 07 | электро и гибрид | 10 | есть |
| 70 | Polestar 4 | `model-polestar-4.webp` | Polestar 4 | электро | 10 | новая |
| 71 | Lynk & Co Z20 | `model-lynk-co-z20.webp` | Lynk & Co Z20 | электро | 9 | новая |
| 72 | Haval Raptor | `model-haval-raptor.webp` | Haval Raptor | гибрид, есть бензиновая версия | 9 | новая |
| 73 | Tank 300 Hi4-T | `model-tank-300.webp` | Tank 300 Hi4-T | гибрид | 9 | новая |
| 74 | Hongqi HQ9 | `model-hongqi-hq9.webp` | Hongqi HQ9 | гибрид | 9 | новая |
| 75 | Yangwang U7 | `model-yangwang-u7.webp` | Yangwang U7 | электро и гибрид | 8 | новая |
| 76 | Geely Galaxy L6 | `model-geely-galaxy-l6.webp` | Geely Galaxy L6 | гибрид | 8 | есть |
| 77 | Zeekr Mix | `model-zeekr-mix.webp` | Zeekr Mix | электро | 8 | есть |
| 78 | Nio ES6 | `model-nio-es6.webp` | Nio ES6 | электро | 8 | новая |
| 79 | Nio ET7 | `model-nio-et7.webp` | Nio ET7 | электро | 8 | новая |
| 80 | Xpeng G7 | `model-xpeng-g7.webp` | Xpeng G7 | электро | 8 | новая |
| 81 | Hycan Z03 | `model-hycan-z03.webp` | Hycan Z03 | электро | 8 | новая |
| 82 | Arcfox Alpha S | `model-arcfox-alpha-s.webp` | Arcfox Alpha S | электро | 8 | новая |
| 83 | Deepal L06 | `model-deepal-l06.webp` | Deepal L06 | электро и гибрид | 7 | есть |
| 84 | Chery eQ5 | `model-chery-eq5.webp` | Chery eQ5 | электро | 7 | новая |
| 85 | Tank 500 Hi4-T/Z | `model-tank-500-z.webp` | Tank 500 Hi4-T/Z | гибрид | 7 | новая |
| 86 | Dongfeng Aeolus L8 | `model-dongfeng-aeolus-l8.webp` | Dongfeng Aeolus L8 | гибрид | 7 | есть |
| 87 | Wuling Starlight S | `model-wuling-starlight-s.webp` | Wuling Starlight S | электро и гибрид | 7 | новая |
| 88 | Weltmeister W6 | `model-weltmeister-w6.webp` | Weltmeister W6 | электро | 7 | новая |
| 89 | Li Auto Mega | `model-lixiang-mega.webp` | Li Auto Mega | электро | 6 | есть |
| 90 | Nio ES8 | `model-nio-es8.webp` | Nio ES8 | электро | 6 | новая |
| 91 | Nio Firefly | `model-nio-firefly.webp` | Nio Firefly | электро | 6 | новая |
| 92 | GAC Trumpchi E9 | `model-gac-trumpchi-e9.webp` | GAC Trumpchi E9 | гибрид | 6 | новая |
| 93 | Smart #1 | `model-smart-1.webp` | Smart #1 | электро | 6 | новая |
| 94 | Smart #5 | `model-smart-5.webp` | Smart #5 | электро и гибрид | 6 | новая |
| 95 | Lotus Eletre | `model-lotus-eletre.webp` | Lotus Eletre | электро | 6 | новая |
| 96 | BYD Seal 05 | `model-byd-seal-05.webp` | BYD Seal 05 | гибрид | 5 | есть |
| 97 | BYD Frigate 07 | `model-byd-frigate-07.webp` | BYD Frigate 07 | гибрид | 5 | есть |
| 98 | BYD Xia | `model-byd-xia.webp` | BYD Xia | гибрид | 5 | есть |
| 99 | Nio ET5 | `model-nio-et5.webp` | Nio ET5 | электро | 5 | новая |
| 100 | Changan Lumin | `model-changan-lumin.webp` | Changan Lumin | электро | 5 | есть |
| 101 | GAC Aion Hyptec HT | `model-gac-aion-hyptec-ht.webp` | GAC Hyptec HT | электро | 5 | новая |
| 102 | Exeed Exlantix ES | `model-exeed-exlantix-es.webp` | Exeed Exlantix ES | электро | 5 | новая |
| 103 | Jetour Shanhai T1 | `model-jetour-shanhai-t1.webp` | Jetour Shanhai T1 | гибрид | 5 | новая |
| 104 | Ora Ballet Cat | `model-ora-ballet-cat.webp` | Ora Ballet Cat | электро | 5 | новая |
| 105 | IM Motors LS6 | `model-im-ls6.webp` | IM Motors LS6 | электро и гибрид | 5 | новая |
| 106 | Wuling Yangguang | `model-wuling-yangguang.webp` | Wuling Yangguang | электро | 5 | новая |
| 107 | Neta V | `model-neta-v.webp` | Neta V | электро | 5 | новая |
| 108 | Neta X | `model-neta-x.webp` | Neta X | электро | 5 | новая |
| 109 | Polestar 2 | `model-polestar-2.webp` | Polestar 2 | электро | 5 | новая |
| 110 | BYD Chazor | `model-byd-chazor.webp` | BYD Chazor | гибрид | 4 | есть |
| 111 | Nio ET5T | `model-nio-et5t.webp` | Nio ET5T | электро | 4 | новая |
| 112 | Nio ET9 | `model-nio-et9.webp` | Nio ET9 | электро | 4 | новая |
| 113 | Nio Onvo L60 | `model-nio-onvo-l60.webp` | Nio Onvo L60 | электро | 4 | новая |
| 114 | GAC Aion UT | `model-gac-aion-ut.webp` | GAC Aion UT | электро | 4 | новая |
| 115 | Chery eQ1 | `model-chery-eq1.webp` | Chery eQ1 | электро | 4 | новая |
| 116 | IM Motors LS7 | `model-im-ls7.webp` | IM Motors LS7 | электро | 4 | новая |
| 117 | Wuling Bingo | `model-wuling-bingo.webp` | Wuling Bingo | электро | 4 | новая |
| 118 | Venucia Big V | `model-venucia-big-v.webp` | Venucia Big V | электро и гибрид | 4 | новая |
| 119 | BYD Qin Pro | `model-byd-qin-pro.webp` | BYD Qin Pro | гибрид | 3 | есть |
| 120 | Geely Geometry G6 | `model-geely-geometry-g6.webp` | Geely Geometry G6 | электро | 3 | есть |
| 121 | Lynk & Co Z10 | `model-lynk-co-z10.webp` | Lynk & Co Z10 | электро | 3 | новая |
| 122 | AITO Seres 7 | `model-aito-seres-7.webp` | AITO Seres 7 | электро и гибрид | 3 | новая |
| 123 | Jetour Shanhai L6/L7/L9 | `model-jetour-shanhai-l6-l7-l9.webp` | Jetour Shanhai L6/L7/L9 | гибрид | 3 | новая |
| 124 | Roewe M7 DMH | `model-roewe-m7.webp` | Roewe M7 DMH | гибрид, есть бензиновая версия | 3 | новая |
| 125 | Wuling Air EV | `model-wuling-air-ev.webp` | Wuling Air EV | электро | 3 | новая |
| 126 | Neta U | `model-neta-u.webp` | Neta U | электро | 3 | новая |
| 127 | HiPhi Y | `model-hiphi-y.webp` | HiPhi Y | электро | 3 | новая |
| 128 | Arcfox Kaola | `model-arcfox-kaola.webp` | Arcfox Kaola | электро | 3 | новая |
| 129 | Livan 9 | `model-livan-9.webp` | Livan 9 | гибрид, есть бензиновая версия | 3 | новая |
| 130 | Fangchengbao Tai 7 | `model-fangchengbao-tai-7.webp` | Fangchengbao Tai 7 | гибрид | 2 | новая |
| 131 | Lynk & Co 01 | `model-lynk-co-01.webp` | Lynk & Co 01 | гибрид, есть бензиновая версия | 2 | новая |
| 132 | Luxeed S7 | `model-luxeed-s7.webp` | Luxeed S7 | электро | 2 | новая |
| 133 | Maextro S800 | `model-maextro-s800.webp` | Maextro S800 | электро и гибрид | 2 | новая |
| 134 | Xpeng X9 | `model-xpeng-x9.webp` | Xpeng X9 | электро и гибрид | 2 | новая |
| 135 | iCar 03T | `model-icar-03t.webp` | iCar 03T | электро | 2 | новая |
| 136 | Haval H6 | `model-haval-h6.webp` | Haval H6 | гибрид | 2 | новая |
| 137 | Wey 07 | `model-wey-07.webp` | Wey 07 | гибрид | 2 | новая |
| 138 | Dongfeng Aeolus E70 | `model-dongfeng-aeolus-e70.webp` | Dongfeng Aeolus E70 | электро | 2 | есть |
| 139 | IM Motors L6 | `model-im-l6.webp` | IM Motors L6 | электро | 2 | новая |
| 140 | IM Motors LS9 | `model-im-ls9.webp` | IM Motors LS9 | гибрид | 2 | новая |
| 141 | Polestar 3 | `model-polestar-3.webp` | Polestar 3 | электро | 2 | новая |
| 142 | Lotus Emeya | `model-lotus-emeya.webp` | Lotus Emeya | электро | 2 | новая |
| 143 | Livan 7 | `model-livan-7.webp` | Livan 7 | электро и гибрид | 2 | новая |
| 144 | Jishi 01 | `model-jishi-01.webp` | Jishi 01 | гибрид | 2 | новая |
| 145 | Nio ES7 | `model-nio-es7.webp` | Nio ES7 | электро | 1 | новая |
| 146 | Nio Onvo L90 | `model-nio-onvo-l90.webp` | Nio Onvo L90 | электро | 1 | новая |
| 147 | Leapmotor B01 | `model-leapmotor-b01.webp` | Leapmotor B01 | электро | 1 | новая |
| 148 | Changan Benben E-Star | `model-changan-benben-e-star.webp` | Changan Benben E-Star | электро | 1 | есть |
| 149 | GAC Aion LX | `model-gac-aion-lx.webp` | GAC Aion LX | электро | 1 | новая |
| 150 | GAC Aion Hyptec GT | `model-gac-aion-hyptec-gt.webp` | GAC Hyptec GT | электро | 1 | новая |
| 151 | Chery Tiggo 7 | `model-chery-tiggo-7.webp` | Chery Tiggo 7 | гибрид | 1 | новая |
| 152 | Chery Tiggo 8 | `model-chery-tiggo-8.webp` | Chery Tiggo 8 | гибрид | 1 | новая |
| 153 | Ora Lightning Cat | `model-ora-lightning-cat.webp` | Ora Lightning Cat | электро | 1 | новая |
| 154 | Dongfeng Forthing V9 | `model-dongfeng-forthing-v9.webp` | Dongfeng Forthing V9 | гибрид | 1 | есть |
| 155 | M-Hero M817 | `model-m-hero-m817.webp` | M-Hero M817 | гибрид | 1 | новая |
| 156 | Roewe iMAX8 EV | `model-roewe-imax8-ev.webp` | Roewe iMAX8 EV | электро | 1 | новая |
| 157 | MG ZS EV | `model-mg-zs-ev.webp` | MG ZS EV | электро | 1 | новая |
| 158 | Baojun Yep | `model-baojun-yep.webp` | Baojun Yep | электро | 1 | новая |
| 159 | Neta S | `model-neta-s.webp` | Neta S | электро и гибрид | 1 | новая |
| 160 | Jiyue 01 | `model-jiyue-01.webp` | Jiyue 01 | электро | 1 | новая |
| 161 | Smart #3 | `model-smart-3.webp` | Smart #3 | электро | 1 | новая |
| 162 | BAIC Beijing X55 | `model-baic-x55.webp` | BAIC X55 | гибрид | 1 | новая |
| 163 | JAC Yiwei 3 | `model-jac-yiwei-3.webp` | JAC Yiwei 3 | электро | 1 | новая |

## Иностранные марки – не рисовать до решения Артёма (40)

Китайские версии иностранных марок. Делаем ли на них страницы, Артём ещё не решил. BMW i3 – образец только седан i3 eDrive35L (2022+), не старый хэтчбек.

| № | Машина | Файл | Искать образец на Commons | Тип | Спрос/мес | Марка на сайте |
|---|---|---|---|---|---|---|
| 1 | Tesla Model 3 | `model-tesla-model-3.webp` | Tesla Model 3 | электро | 2004 (ремонт и ТО 12) | новая |
| 2 | Tesla Model Y | `model-tesla-model-y.webp` | Tesla Model Y | электро | 671 | новая |
| 3 | BMW i3 | `model-bmw-i3.webp` | BMW i3 | электро | 628 | новая |
| 4 | Nissan N7 | `model-nissan-n7.webp` | Nissan N7 | электро | 295 | новая |
| 5 | Mazda EZ-60 | `model-mazda-ez-60.webp` | Mazda EZ-60 | электро и гибрид | 264 | новая |
| 6 | Mazda EZ-6 | `model-mazda-ez-6.webp` | Mazda EZ-6 | электро и гибрид | 143 | новая |
| 7 | Volkswagen ID.4 | `model-volkswagen-id-4.webp` | Volkswagen ID.4 | электро | 126 | новая |
| 8 | Toyota bZ3X | `model-toyota-bz3x.webp` | Toyota bZ3X | электро | 123 | новая |
| 9 | Honda e:NS1 | `model-honda-e-ns1.webp` | Honda e:NS1 | электро | 99 | новая |
| 10 | Audi E5 Sportback | `model-audi-e5-sportback.webp` | Audi E5 Sportback | электро | 92 | новая |
| 11 | Toyota bZ5 | `model-toyota-bz5.webp` | Toyota bZ5 | электро | 71 | новая |
| 12 | BMW iX3 | `model-bmw-ix3.webp` | BMW iX3 | электро | 70 | новая |
| 13 | Mercedes EQE SUV | `model-mercedes-eqe-suv.webp` | Mercedes EQE SUV | электро | 54 | новая |
| 14 | KIA EV6 | `model-kia-ev6.webp` | KIA EV6 | электро | 50 | новая |
| 15 | Mercedes EQS | `model-mercedes-eqs.webp` | Mercedes EQS | электро | 48 | новая |
| 16 | BMW iX1 | `model-bmw-ix1.webp` | BMW iX1 | электро | 47 (ремонт и ТО 6) | новая |
| 17 | Buick Velite 6 | `model-buick-velite-6.webp` | Buick Velite 6 | электро | 47 | новая |
| 18 | BMW i5 | `model-bmw-i5.webp` | BMW i5 | электро | 46 | новая |
| 19 | Toyota bZ4X | `model-toyota-bz4x.webp` | Toyota bZ4X | электро | 36 | новая |
| 20 | Volkswagen ID.3 | `model-volkswagen-id-3.webp` | Volkswagen ID.3 | электро | 35 | новая |
| 21 | Volkswagen ID.6 | `model-volkswagen-id-6.webp` | Volkswagen ID.6 | электро | 31 | новая |
| 22 | Audi Q4 e-tron | `model-audi-q4-e-tron.webp` | Audi Q4 e-tron | электро | 30 | новая |
| 23 | Cadillac Lyriq | `model-cadillac-lyriq.webp` | Cadillac Lyriq | электро | 29 | новая |
| 24 | Mercedes EQB | `model-mercedes-eqb.webp` | Mercedes EQB | электро | 26 | новая |
| 25 | Toyota bZ3 | `model-toyota-bz3.webp` | Toyota bZ3 | электро | 22 | новая |
| 26 | Volkswagen ID.7 | `model-volkswagen-id-7.webp` | Volkswagen ID.7 | электро | 20 | новая |
| 27 | Mercedes EQA | `model-mercedes-eqa.webp` | Mercedes EQA | электро | 19 | новая |
| 28 | Honda e:NS2 | `model-honda-e-ns2.webp` | Honda e:NS2 | электро | 17 | новая |
| 29 | Volkswagen ID.UNYX | `model-volkswagen-id-unyx.webp` | Volkswagen ID.UNYX | электро | 15 | новая |
| 30 | Toyota bZ7 | `model-toyota-bz7.webp` | Toyota bZ7 | электро | 12 | новая |
| 31 | Audi Q6 e-tron | `model-audi-q6-e-tron.webp` | Audi Q6 e-tron | электро | 9 | новая |
| 32 | Honda Ye P7 | `model-honda-ye-p7.webp` | Honda Ye P7 | электро | 7 | новая |
| 33 | Audi Q5 e-tron | `model-audi-q5-e-tron.webp` | Audi Q5 e-tron | электро | 5 | новая |
| 34 | KIA EV5 | `model-kia-ev5.webp` | KIA EV5 | электро | 4 | новая |
| 35 | Volvo EX90 | `model-volvo-ex90.webp` | Volvo EX90 | электро | 3 | новая |
| 36 | Audi A6L e-tron | `model-audi-a6l-e-tron.webp` | Audi A6L e-tron | электро | 2 | новая |
| 37 | Nissan Frontier Pro | `model-nissan-frontier-pro.webp` | Nissan Frontier Pro | гибрид | 1 | новая |
| 38 | Volvo EX30 | `model-volvo-ex30.webp` | Volvo EX30 | электро | 1 | новая |
| 39 | Volvo ES90 | `model-volvo-es90.webp` | Volvo ES90 | электро | 1 | новая |
| 40 | Buick Electra E5 | `model-buick-electra-e5.webp` | Buick Electra E5 | электро | 1 | новая |

## Не рисовать – в Минске спроса нет (57)

Geely Geometry M6, Geely Radar RD6, Luxeed V9, Stelato S9, Nio EC6, Nio EC7, Xpeng P7+, Leapmotor B05, Deepal E07, GAC Aion RT, Chery Fulwin A8, Chery Fulwin T6, Chery Fulwin T9, Chery Fulwin T10, Chery Fulwin A9, Chery Arrizo 8, Chery eQ7, Omoda E5, Jaecoo J7, Jaecoo J5 EV, Wey Lanshan, Wey Gaoshan, Wey Coffee 01, Wey Coffee 02, Wey Mocha PHEV, Dongfeng Forthing T5 EVO, Hongqi EH7, Hongqi EHS7, Hongqi HS6, Hongqi Tiangong, Roewe D7, Roewe D5X, IM Motors L7, MG ES5, MG HS, MG7, Wuling Cloud EV, Baojun Yunduo, Baojun Xiangjing, Baojun KiWi EV, Neta GT, Neta L, Neta Aya, Neta Z, Jiyue 07, Hycan A06, Hycan V09, BAIC Beijing EU5, JAC E10X, JAC E-JS4, Skyworth EV6, Skyworth HT-i, Weltmeister E5, Shangjie H5, Yuanhang Y6, Hyundai Elexio, Volvo EM90
