# Задача: фото первых экранов (hero) для evolutioncarservice.com

Рабочий документ. Генерация идёт частями, по 10 картинок за подход.
Срез на 01.12.2026.

---

## 1. Зачем

У каждой страницы сайта должно быть своё фото первого экрана. Раньше
страницы делили общие заглушки (`img/svc-to.webp`, `img/svc-diag.webp`,
`img/svc-rus.webp`, `img/why-service.webp`), из-за чего разделы выглядели
одинаково. Уникальный кадр нужен и для вида, и для выдачи.

Фото генерируются, а не берутся из фотобанка: снимков под каждую связку
«услуга × марка» физически нет.

**Главное правило (01.12.2026): машина в кадре – настоящая.** Каждая
картинка генерируется от реального фото этой марки и модели (образец), а не
по текстовому описанию силуэта. По описанию модель рисует выдуманные машины:
так были сделаны первые 46 + 13 кадров (L6 не L6, у Lixiang минивэн). Без
образца модель не генерируем. Проверяет не человек, а судья (раздел 8).

---

## 2. Канон кадра

Единый стиль, от него не отступать – иначе страницы перестанут выглядеть
одним сайтом.

- **Место.** Тёмный лофт-цех: открытый красный кирпич, чёрные стальные
  колонны и фермы, полированный серый бетонный пол.
- **Фон.** Синие двухстоечные подъёмники, на них ещё 1–2 машины в
  расфокусе, стеллажи с запчастями, чёрные и синие тележки с инструментом.
- **Свет.** Приглушённый, кинематографический: тёплые промышленные лампы
  плюс холодный дневной свет из высоких окон. Малая глубина резкости,
  оптика ~35 мм.
- **Композиция.** Машина и мастер **справа**. **Левая треть кадра пустая
  и тёмная** – туда ложится заголовок. Это обязательное требование.
- **Мастер.** Европеец, славянская внешность, светлая кожа. В промте писать
  явно: `white European male mechanic`. Без этого модель рисует азиатов,
  потому что машины китайские. Форма простая чёрная: рубашка, брюки,
  чёрные нитриловые перчатки. Лица делать разными – возраст, цвет волос,
  борода или без.
- **Чего быть не должно.** Текста, надписей, цифр, вывесок, названий
  марок, шильдиков, логотипов, читаемых номерных знаков, водяных знаков.
  Руки – анатомически верные, пять пальцев.

Эталоны для сверки: `img/hero/uslugi.webp` (общий план цеха),
`img/hero/to-byd.webp` (мастер у открытого капота).

---

## 3. Технические требования

| Параметр | Значение |
|---|---|
| Формат | WebP, `cwebp -q 85` |
| Размер | 1672 × 941 (16:9) |
| Папка | `img/hero/` |
| Вес | ориентир 110–175 КБ |
| В HTML | `width="1672" height="941"`, `fetchpriority="high"` |

**Имена файлов**

| Тип страницы | Имя | Пример |
|---|---|---|
| Раздел | `<раздел>.webp` | `uslugi.webp`, `marki.webp`, `ceny.webp`, `blog.webp` |
| Услуга | `<услуга>.webp` | `to.webp`, `diagnostika.webp`, `tormoza.webp` |
| Марка | `brand-<марка>.webp` | `brand-zeekr.webp` |
| Модель | `model-<марка>-<модель>.webp` | `model-byd-han.webp` |
| Услуга × марка | `<услуга>-<марка>.webp` | `to-zeekr.webp`, `diagnostika-byd.webp` |

Транслитерация в именах услуг исторически неровная (`to`, `diagnostika`,
`tormoza`, `podveska`, `proshivka`, `remont`, `rusifikaciya`,
`prilozheniya`, `batareya`, но при этом `oil-change`, `body-repair`,
`parts`, `master-account`, `sim-internet`, `pandora-alarm`,
`air-conditioning`). Менять не надо – ссылки уже проставлены.

---

## 4. Что уже сделано

Всего в `img/hero/` – **80 файлов**.

| Группа | Готово | Файлы |
|---|---|---|
| Разделы и услуги | 21 из 21 | `uslugi`, `marki`, `ceny`, `blog`, `kak-proehat`, `to`, `diagnostika`, `tormoza`, `podveska`, `batareya`, `remont`, `rusifikaciya`, `proshivka`, `prilozheniya`, `air-conditioning`, `body-repair`, `oil-change`, `master-account`, `pandora-alarm`, `parts`, `sim-internet` |
| Марки | 11 из 11 | `brand-*` – все марки |
| Модели | 35 из 35 | `model-*` – все модели |
| Услуга × марка | **13 из 176** | `to-*` (все 11 марок), `diagnostika-byd`, `rusifikaciya-byd` |

### Страницы без своего фото (переиспользуют чужое)

Отдельная линия работ, к связкам «услуга × марка» отношения не имеет:

| Страница | Стоит сейчас |
|---|---|
| Главная `/` | `hero/uslugi.webp` – делит со страницей «Услуги» |
| `/about/` | старое `img/why-service.webp` |
| `/contacts/` | старое `img/why-service.webp` |
| `/works/` | старое `img/why-service.webp` |
| `/blog/diagnostika-kitayskogo-gibrida/` | `hero/diagnostika.webp` |
| `/blog/elektromobil-zimoy-v-minske/` | `hero/batareya.webp` |
| `/blog/maslo-v-reduktore-elektromobilya/` | `hero/to.webp` |
| `/blog/master-akkaunt-kitayskogo-avto/` | `hero/prilozheniya.webp` |
| `/blog/prilozhenie-zeekr-v-belarusi/` | старое `img/hero-zeekr.webp`, 25 КБ, мелкое |
| `/blog/rusifikaciya-mashiny-iz-kitaya/` | `hero/rusifikaciya.webp` |

---

## 5. Что осталось: матрица «услуга × марка»

**16 услуг × 11 марок = 176 страниц.** Своё фото есть у 13, осталось **163**.

Марки: `avatr`, `byd`, `changan`, `deepal`, `dongfeng`, `faw`, `geely`,
`lixiang`, `voyah`, `xiaomi`, `zeekr`.

| Услуга | Папка | Файл услуги | Готово по маркам |
|---|---|---|---|
| ТО | `maintenance` | `to.webp` | **11 из 11 – закрыто** |
| Диагностика | `diagnostics` | `diagnostika.webp` | 1 из 11 (byd) |
| Русификация | `russification` | `rusifikaciya.webp` | 1 из 11 (byd) |
| Ремонт | `repair` | `remont.webp` | 0 из 11 |
| Тормоза | `brakes` | `tormoza.webp` | 0 из 11 |
| Ходовая и подвеска | `suspension` | `podveska.webp` | 0 из 11 |
| Высоковольтная батарея | `high-voltage-battery` | `batareya.webp` | 0 из 11 |
| Прошивка и обновление ПО | `software-update` | `proshivka.webp` | 0 из 11 |
| Установка приложений | `apps` | `prilozheniya.webp` | 0 из 11 |
| Заправка кондиционера | `air-conditioning` | `air-conditioning.webp` | 0 из 11 |
| Замена масла | `oil-change` | `oil-change.webp` | 0 из 11 |
| Кузовной ремонт | `body-repair` | `body-repair.webp` | 0 из 11 |
| Мастер-аккаунт | `master-account` | `master-account.webp` | 0 из 11 |
| Сигнализация Pandora | `pandora-alarm` | `pandora-alarm.webp` | 0 из 11 |
| Запчасти из Китая | `parts` | `parts.webp` | 0 из 11 |
| SIM и интернет | `sim-internet` | `sim-internet.webp` | 0 из 11 |

Пока у связки нет своего файла, страница показывает общее фото услуги –
это рабочее состояние, не поломка.

### Модельные подстраницы (21 штука)

Своё фото им не генерируем – наследуют фото своей марки
(`maintenance/voyah/free` берёт `to-voyah.webp`).

`apps/deepal/s05`, `apps/deepal/s07`, `apps/dongfeng/vigo`,
`maintenance/byd/song-plus`, `maintenance/geely/atlas-pro`,
`maintenance/geely/ex5`, `maintenance/geely/monjaro`,
`maintenance/voyah/free`, `oil-change/byd/song-plus`,
`oil-change/geely/monjaro`, `parts/byd/song-plus`, `parts/byd/yuan-up`,
`parts/deepal/s07`, `parts/geely/ex2`, `parts/voyah/free`,
`russification/byd/song-plus`, `russification/deepal/s05`,
`russification/deepal/s07`, `russification/geely/monjaro`,
`russification/voyah/free`, `russification/xiaomi/yu7`.

---

## 6. Порядок работы

Пачка = **до 10 картинок**. Разумная единица – одна строка матрицы, то есть
одна услуга по всем 11 маркам (тогда это две подачи: 10 + 1, либо 11 за раз,
если пользователь не против).

1. Проверить окружение Codex; у всех моделей марки есть образец (`cars.json`).
2. `gen.py <цели>` – отвязанно (nohup), по одной, без параллели. Генерация,
   проверка судьёй и WebP – внутри; по журналу видно OK / FAIL.
3. FAIL – посмотреть причину в журнале, при нужде заменить образец
   (`refs.py <марка-модель>`), перезапустить цель.
4. `apply.py <папка услуги>` – подстановка, проверка битых путей.
5. Коммит, пуш.
6. Отчёт страницей: сетка «образец | результат» и ссылки на страницы.
7. Обновить раздел «Что уже сделано» в этом файле и `PROJECT_STATE.md`.

Рабочая папка – `.genimg/` в корне репозитория, она в `.gitignore`:
образцы `.genimg/refs/`, попытки и вердикты судьи `.genimg/gen/<цель>/`.
Старые скрипты `gen.sh` и `apply.py` из `.genimg/` (облачная сессия) заменены
на `proto/hero/`.

---

## 7. Окружение

```bash
codex --version        # нет → npm i -g @openai/codex
codex login status     # должно быть «Logged in using ChatGPT»
which convert cwebp    # нет → apt-get install -y imagemagick webp
```

Подробности – в скилле `codex` (`/root/.claude/skills/codex/`).

---

## 8. Система: proto/hero/ (с 01.12.2026)

Всё в репо, папка `proto/hero/` (на боевой не выкладывается):

| Файл | Что делает |
|---|---|
| `cars.json` | реестр 35 моделей: образец (файл Commons, лицензия), модель по умолчанию для страницы марки |
| `refs.py` | ищет фото модели на Wikimedia Commons, Codex выбирает кадр спереди-сбоку, качает в `.genimg/refs/` |
| `gen.py` | генерирует цель от образца (`codex exec -i`), судья Codex Sol сверяет детали, до 3 попыток, WebP в `img/hero/` |
| `apply.py` | ставит `<услуга>-<марка>.webp` на страницы услуги и модельные подстраницы, проверяет битые пути |

```bash
python3 -I proto/hero/refs.py                      # образцы для моделей без ref
python3 -I proto/hero/gen.py model-byd-han to-zeekr  # цели: brand-<м>, model-<м>-<модель>, <услуга>-<м>
python3 -I proto/hero/apply.py repair brakes       # подстановка
python3 -I proto/hero/apply.py --check             # битые пути
```

Судья сверяет силуэт, фары, бампер, окна, диски, зеркала и ручки, плюс
значки, текст, пустую левую треть, руки и европейца-мастера. Проходит
same_model ≥ 8 без промаха по силуэту и фарам. Контроль 01.12: выдуманное
фото L6 – 2/10, настоящее – 10/10. Судья иногда бракует годное (лишняя
попытка), выдуманное пропускать не должен. Журнал – `.genimg/gen/run.log`
(OK / TRY / FAIL). После трёх провалов файл на сайте не меняется.

Для «услуга × марка» модель марки выбирается по кругу: разные услуги одной
марки показывают разные её модели.

На маке Python без SSL-сертификатов – сеть через curl; WebP – ffmpeg libwebp
(cwebp и ffprobe не нужны). Список целей передавать через bash: zsh не
делит строку на слова.

## 8а. Старый шаблон промта (до 01.12, по силуэту – не использовать)

Вызов – ровно по одной картинке. `< /dev/null` обязателен, иначе
Codex повиснет на чтении stdin.

```bash
codex exec -m gpt-5.6-luna -c model_reasoning_effort=low -s workspace-write \
  --skip-git-repo-check -C "$DIR" -o "$name.log" \
"Сгенерируй одно изображение встроенным imagegen. Пропорции: 16:9.
Скопируй текст между маркерами в imagegen дословно, символ в символ. Не перефразируй, не сокращай, не дополняй.

=== НАЧАЛО ПРОМТА ===
Photorealistic cinematic interior photograph of a modern industrial loft car service centre. Exposed dark red brick walls, black steel columns and black roof trusses, polished grey concrete floor, blue and black tool trolleys, shelves with parts softly blurred in the background, two more cars on two-post lifts far in the background, moody dark atmosphere with warm practical lights and cool daylight from high windows, shallow depth of field, 35mm lens look, high dynamic range, ultra detailed.

Main subject placed on the RIGHT half of the frame: <ОПИСАНИЕ МАШИНЫ> <ОПИСАНИЕ ДЕЙСТВИЯ С МАСТЕРОМ>

The mechanic is a white European man of Eastern European appearance with fair skin, clearly not of Asian descent.

Composition: the LEFT third of the frame is deliberately empty, darker and uncluttered, showing only the shop floor and distant blurred background, so that text can be overlaid there. The car and the mechanic are clearly on the right side of the frame.

Cars keep their native brand emblems in their native place, crisp and undistorted. No other text, lettering, numbers or signage anywhere in the image. No license plate characters. Hands must be anatomically correct with exactly five fingers, no deformed or extra fingers. No watermark.
=== КОНЕЦ ПРОМТА ===

Сохрани результат как \$DIR/\$name.png. API-ключи и scripts/image_gen.py не используй. Затем приведи точную строку, которую передал в imagegen." < /dev/null > "$name.out" 2>&1
```

---

## 9. Описания машин по маркам (устарело 01.12)

НЕ использовать: по этим описаниям модель рисует выдуманные машины. Машина
теперь берётся с образца из `proto/hero/cars.json`. Таблица оставлена для
истории.

| Марка | Описание |
|---|---|
| Avatr | `a large futuristic Chinese electric coupe-SUV in deep metallic blue, very sleek sloping roofline, sharp angular split headlights, frameless doors, flush door handles, huge dark alloy wheels.` |
| BYD | `a modern Chinese electric crossover in silver metallic, clean flowing surfaces, slim LED headlights connected by a light strip, body-coloured handles, multi-spoke alloy wheels.` |
| Changan | `a compact modern Chinese plug-in hybrid family crossover in pearl white, clean conventional proportions, slim LED headlights, body-coloured door handles, silver roof rails, five-spoke alloy wheels.` |
| Deepal | `a sporty Chinese electric coupe-crossover in light metallic ice blue, strongly sloping fastback roofline, thin full-width LED light strip, flush door handles, large aerodynamic two-tone alloy wheels.` |
| Dongfeng | `a small boxy Chinese electric city crossover in soft mint green, tall upright glasshouse, rounded friendly shapes, round LED headlights, black wheel arch cladding, compact silver alloy wheels.` |
| FAW | `a tall boxy Chinese electric MPV van in clean white, very upright body, big flat windscreen, sliding side door, high roof, simple steel-look wheels with plastic covers.` |
| Geely | `a mid-size Chinese crossover in dark graphite grey, confident upright stance, wide grille panel, sharp LED headlights, chrome window trim, large alloy wheels.` |
| Lixiang | `a large Chinese extended-range hybrid SUV in matte white, boxy premium proportions, full-width LED light bar across the nose, roof rails, big six-spoke alloy wheels.` |
| Voyah | `a large premium Chinese electric SUV in deep metallic forest green, imposing upright stance, broad chrome-free grille panel, full-width LED light bar, chunky body cladding, big polished multi-spoke alloy wheels.` |
| Xiaomi | `a sleek modern Chinese electric SUV in light silver grey, very smooth minimalist surfaces with no sharp creases, slim wraparound LED headlights, flush door handles, large turbine-style alloy wheels.` |
| Zeekr | `a sleek modern Chinese electric shooting-brake crossover in dark metallic grey, very low sporty roofline, frameless doors, large flush door handles, a full-width thin LED light bar across the front, large multi-spoke alloy wheels.` |

---

## 10. Действия по услугам

Внутри одной услуги действия надо **разводить**, иначе 11 кадров выйдут
одинаковыми. Ниже – что показывать; конкретную формулировку писать под
каждую марку свою.

| Услуга | Что в кадре |
|---|---|
| ТО | открытый капот или фронтальный багажник, замена салонного фильтра, долив жидкостей, протяжка колёсных болтов, осмотр по чек-листу с планшетом, машина на подъёмнике |
| Диагностика | ноутбук или планшет подключён кабелем к машине, мастер смотрит на график, сканер в руках |
| Ремонт | снятый узел на верстаке, мастер с ключом у открытого капота, разобранный элемент подвески |
| Тормоза | снятое колесо, суппорт и тормозной диск крупно, новые колодки в руках |
| Ходовая и подвеска | машина на подъёмнике, рычаги и стойки снизу, мастер с монтировкой проверяет люфт |
| Высоковольтная батарея | снятая защита днища, батарейный блок снизу, мастер в диэлектрических перчатках с мультиметром |
| Прошивка и обновление ПО | ноутбук на крыле, прогресс-бар на мультимедиа, кабель к OBD |
| Установка приложений | планшет или телефон в руках, экран мультимедиа с сеткой иконок |
| Заправка кондиционера | станция заправки кондиционера со шлангами, подключённая к машине |
| Замена масла | машина на подъёмнике, маслосборник, слив из редуктора, новая канистра |
| Кузовной ремонт | снятая деталь кузова, мастер с полировальной машинкой или шпателем, покрасочная зона |
| Мастер-аккаунт | мастер с телефоном и ноутбуком у открытой двери, экран мультимедиа с меню профиля |
| Сигнализация Pandora | снятая обшивка, жгут проводов, брелок в руке |
| Запчасти из Китая | коробки и упаковки на стеллаже, мастер сверяет деталь с накладной |
| SIM и интернет | открытый лоток SIM-карты, значки сети на экране мультимедиа |

---

## 11. Конвертация

```bash
convert in.png -resize 1672x941^ -gravity center -extent 1672x941 tmp.png
cwebp -q 85 tmp.png -o img/hero/<имя>.webp
```

Codex выдаёт разные пропорции (видели 1774×887, 1774×996, 1672×941,
1280×720), поэтому `^` и `-extent` обязательны – кадрируют по центру до
нужного размера. Если пришло меньше 1672 по ширине, картинка растянется;
для фона это терпимо, но лучше перегенерировать.

Проверка на дубликаты после серии – вывод должен быть пустым:

```bash
md5sum *.png | cut -d' ' -f1 | sort | uniq -d
```

---

## 12. Подстановка на страницы

В каждой странице меняются три вещи: `src` у `img.hero__img`, `width`/`height`
и `og:image`. Делает `.genimg/apply.py` – в нём правится список марок и
имя услуги. Глубина вложенности считается от пути, префикс `../` –
автоматически.

Проверка после подстановки, вывод должен быть пустым:

```bash
cd /root/projects/evolution-service-minsk
for f in $(find services -name index.html); do
  p=$(grep -o 'class="hero__img"[^>]*src="[^"]*"' "$f" | sed 's/.*src="//;s/"//')
  [ -n "$p" ] && [ ! -f "$(dirname "$f")/$p" ] && echo "BROKEN $f -> $p"
done
```

---

## 13. Коммит и выкладка

```bash
git add img/hero/<новые>.webp services/<услуга>
git commit -m "Первый экран <услуга>: свои фото N марок (...)"
git push origin main
```

Remote называется **`origin`**. `github-deford` – это SSH-алиас хоста в
`~/.ssh/config`, а не имя remote: `git push github-deford main` упадёт.

Показ: https://deford2027.github.io/evolution-service-minsk/ (noindex).
Боевой сайт обновляется отдельно и только скриптом
`/root/projects/ev-minsk-hosting/deploy.sh test|prod`.

---

## 14. Грабли

- **Модель рисует азиатов.** Машины китайские, модель достраивает
  контекст. Лечится только явной строкой про европейца в промте.
- **Параллельные запуски путают файлы.** Генерировать строго по одной.
- **Codex висит без `< /dev/null`.** Ждёт stdin.
- **Фоновый запуск через `nohup ... &`** внутри одного вызова Bash
  возвращает управление сразу, и уведомление «команда завершилась»
  приходит от обёртки, а не от скрипта. Следить за прогрессом отдельно,
  по строкам `OK`/`FAIL` в логе.
- **Размер 1920×1080 в старых страницах.** У заглушек `svc-*.webp` был
  именно он. При подстановке новых фото менять на 1672×941, иначе поедет
  вёрстка.
- **`-q 85` достаточно.** Выше – вес растёт, разницы не видно.

---

## 15. Открытый вопрос

Файлы `*.md` в корне репозитория (`CLAUDE.md`, `PROJECT_MAP.md`,
`PROJECT_STATE.md`, этот файл) **попадают на боевой сайт**: в `deploy.sh`
исключены только `proto/`, `varianty/`, `otchety/`, `kartochki/`.
Стоит добавить `--exclude='*.md'` в строку 20 `deploy.sh`, либо перенести
рабочие документы в исключённую папку.
