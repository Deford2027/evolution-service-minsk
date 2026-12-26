#!/usr/bin/env python3
"""Услуга «Замена лобового стекла» (Артём 26.12.2026: «стекла лобовые меняет»): страница, меню, подвал, раздел услуг, карты сайта.
Запуск: python3 -I proto/steklo/sobrat.py <корень>  – репо или снимок боевого. Повторный запуск безопасен.
Образец – services/pre-purchase-inspection/ этого же корня (услуга чата «Кузовной ремонт»), без неё не запускается."""
import hashlib, html, json, pathlib, re, sys
R = pathlib.Path(sys.argv[1]).resolve(); SITE = 'https://evolutioncarservice.com'
SL, PP, HV = 'windshield-replacement', 'pre-purchase-inspection', 'high-voltage-battery'
SKIP = {'proto', 'varianty', 'otchety', 'kartochki', '.git', '.genimg', 'admin'}
rd = lambda p: (R / p).read_text(encoding='utf-8')
o = rd(f'services/{PP}/index.html')
P = re.search(r'<p class="w-crumbs"><a href="([^"]*)">', o)[1].rstrip('/')
def T(t):
    t = html.escape(t, quote=False)
    return re.sub(r'(?<![\w-])(в|и|к|с|у|о|а|на|по|до|за|от|из|не|но|то|мы|ни|со) (?=\S)', lambda m: m[1] + '\xa0', t, flags=re.I).replace(' –', '\xa0–')
MENU, OPIS = 'Замена лобового стекла', 'Подберём лобовое стекло по VIN, привезём и вклеим. Проверим камеру и датчики.'
H1 = 'Замена лобового стекла на электромобиле и гибриде в Минске'
TITLE = 'Замена лобового стекла в Минске: электромобили и гибриды'
DESC = 'Замена лобового стекла на китайских электромобилях и гибридах в Минске. Подбор по VIN, доставка под заказ, проверка камеры и датчиков. Цену назовём до работ.'
POLZA = 'Подберём стекло по VIN вашей машины, вклеим и проверим камеру, датчик дождя и обогрев.'
IMG = 'windshield-replacement.webp' if (R / 'img/hero/windshield-replacement.webp').is_file() else 'remont.webp'
VH = [('Подбор по VIN', 'У одной модели бывает несколько стёкол: с камерой, обогревом, датчиком дождя или проекцией. Заказываем то, что стоит у вас.', 'r7-sklad', 'Запчасти из Китая на складе'),
      ('Замена стекла', 'Срезаем старое стекло, готовим проём и вклеиваем новое.', 'r4-mastera', 'Мастера техцентра за работой'),
      ('Камера и датчики', 'Переставляем их на новое стекло и читаем ошибки систем помощи водителю.', 'why-master', 'Мастер считывает ошибки через ноутбук'),
      ('Проверка перед выдачей', 'Проверяем прилегание, обогрев, дворники и датчик дождя.', 'why-vydacha', 'Выдача машины в техцентре')]
KOG = ['Трещина растёт или пошла от края стекла', 'Скол находится в зоне дворников или перед водителем', 'Камера за стеклом выдаёт ошибку или хуже видит разметку', 'Старое стекло протекает или свистит на скорости']
SH = ['Называете марку, модель и VIN', 'Подбираем стекло и говорим цену и срок доставки', 'Записываем вас, когда стекло приехало', 'Меняем стекло, переставляем камеру и датчики', 'Проверяем ошибки и отдаём машину']
BER = 'Закрываем кузов и салон перед срезкой, а проём осматриваем до установки. Если нашли ржавчину или старый ремонт, сначала показываем вам.'
FAQ = [('Сколько стоит замена лобового стекла?', 'Зависит от модели и от того, есть ли в стекле обогрев, камера или проекция. Цену стекла и работы назовём после подбора по VIN, до заказа.'),
       ('Стекло есть в наличии или его надо ждать?', 'Для большинства китайских моделей стёкла возим под заказ. Наличие и срок скажем, когда подберём стекло по VIN.'),
       ('За стеклом камера. После замены она будет работать?', 'Переставим камеру и прочитаем ошибки. Нужна ли вашей модели отдельная калибровка, скажем при записи, а не после работы.'),
       ('Можно ли сразу ехать после замены?', 'Клею нужно время, чтобы схватиться. Сколько подождать с вашей машиной и когда можно на мойку, мастер скажет при выдаче.'),
       ('Обязательно менять стекло, если на нём скол?', 'Не всегда. Покажите скол мастеру: он скажет, можно ли с ним ездить и чем вы рискуете.'),
       ('Меняете стёкла на бензиновых машинах?', 'Нет, мы работаем с электромобилями и гибридами из Китая.')]
n = 0
def wr(p, s):
    global n
    f = R / p; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists() or f.read_text(encoding='utf-8') != s: f.write_text(s, encoding='utf-8'); n += 1
def blok(t, name, fn):
    m = re.search(r'<section\b[^>]*data-name="' + re.escape(name) + r'".*?</section>', t, re.S); assert m, name
    return t[:m.start()] + fn(m[0]) + t[m.end():]
def z(pat, new, s, c=1):
    s, k = re.subn(pat, lambda m: new(m) if callable(new) else new, s, count=c, flags=re.S); assert k, pat; return s

# ---------- страница ----------
t = o; u = f'/services/{SL}/'
def hero(s):
    s = z(r'<img class="hero__img" src="[^"]*"', f'<img class="hero__img" src="../../img/hero/{IMG}"', s); s = z(r'alt="[^"]*" fetchpriority', 'alt="Замена лобового стекла в техцентре" fetchpriority', s)
    s = z(r'( / )[^/<]*</p><h1>.*?</h1>', lambda m: f'{m[1]}Лобовое стекло</p><h1>{T(H1)}</h1>', s)
    s = z(r'(</h1>\s*<p>).*?(</p>)', lambda m: m[1] + T(POLZA) + m[2], s); s = z(r'(href="#zapis">).*?(</a>)', lambda m: m[1] + 'Подобрать стекло' + m[2], s)
    return s.replace('<td>скажем при записи</td>', '<td>скажем после подбора стекла</td>').replace('Что именно проверите?', 'Что именно получу?')
t = blok(t, 'Первый экран', hero)
kart = ''.join(f'<article class="w-card"><img class="w-photo" src="{P}/img/works/{i}.webp" alt="{a}" loading="lazy" data-zoom><h3>{T(h)}</h3><p>{T(x)}</p></article>' for h, x, i, a in VH)
def vhod(s):
    s = z(r'(<h2 class="w-kicker">).*?(</h2>)', lambda m: m[1] + 'Что входит в замену лобового стекла' + m[2], s)
    return z(r'(<div class="w-grid"[^>]*>).*</article></div>(<ul>.*?</ul>)?', lambda m: m[1] + kart + '</div>', s)
t = blok(t, 'Что вы получаете', vhod)
def kogda(s):
    s = z(r'(<h2 class="w-kicker">).*?</h2><p class="w-title">.*?</p>', lambda m: m[1] + 'Когда нужна замена лобового стекла</h2><p class="w-title">Пора менять, если</p>', s)
    return z(r'<ul>.*?</ul>', '<ul>' + ''.join(f'<li>{T(x)}</li>' for x in KOG) + '</ul>', s)
t = blok(t, 'Когда нужна', kogda)
def shagi(s):
    s = z(r'(<h2 class="w-kicker">).*?</h2><p class="w-title">.*?</p>', lambda m: m[1] + 'Как проходит замена лобового стекла</h2><p class="w-title">От VIN до готовой машины</p>', s)
    s = z(r'(<ol[^>]*>).*?</ol>', lambda m: m[1] + ''.join(f'<li><b>Шаг {i}</b><span>{T(x)}</span></li>' for i, x in enumerate(SH, 1)) + '</ol>', s)
    return z(r'(<b>Как бережём машину:</b> ).*?</p>', lambda m: m[1] + T(BER) + '</p>', s)
t = blok(t, 'Как проходит', shagi)
if 'data-name="Диагностика авто"' in t:
    t = blok(t, 'Диагностика авто', lambda s: z(r'(<h2>.*?</h2><p>).*?(</p>)', lambda m: m[1] + T('За один заезд со стеклом можно проверить и остальное: прочитаем ошибки во всех блоках и скажем, что чинить сейчас, а что подождёт.') + m[2], s))
def faq(s):
    k = [f'<details{" open" if i == 0 else ""}><summary>{T(q)}</summary><p>{T(a)}</p></details>' for i, (q, a) in enumerate(FAQ)]
    return z(r'<h2>.*?</h2><div class="w-faq__cols">.*</div></div></div>', '<h2>Вопросы о замене лобового стекла</h2><div class="w-faq__cols"><div class="w-faq__col">' + ''.join(k[:3]) + '</div><div class="w-faq__col">' + ''.join(k[3:]) + '</div></div></div>', s)
t = blok(t, 'FAQ', faq)
def forma(s):
    s = z(r'<h2>.*?</h2>', '<h2>Подберём лобовое стекло</h2>', s); s = z(r'(id="zap-send"[^>]*>).*?(</button>)', lambda m: m[1] + 'Подобрать стекло' + m[2], s)
    return z(r'Что.подготовить:.*?</p>', 'Что подготовить: марку, модель и VIN. Фото трещины тоже поможет.</p>', s)
t = blok(t, 'Форма и контакт', forma)
MARKI = [(b, nm) for b, nm in (('geely', 'Geely'), ('byd', 'BYD'), ('zeekr', 'Zeekr'), ('voyah', 'Voyah'), ('lixiang', 'Lixiang'), ('dongfeng', 'Dongfeng'), ('changan', 'Changan'), ('deepal', 'Deepal'),
         ('avatr', 'Avatr'), ('faw', 'FAW'), ('xiaomi', 'Xiaomi'), ('tesla', 'Tesla'), ('leapmotor', 'Leapmotor'), ('xpeng', 'Xpeng'), ('hongqi', 'Hongqi'), ('tank', 'Tank')) if (R / f'brands/{b}/index.html').is_file()]
def linki(s):
    l = lambda x: ''.join(f'<a href="{P}{a}">{b}</a>' for a, b in x)
    return z(r'<h2>.*</div>(?=</div>\s*</section>)', '<h2>Рядом по теме</h2><h3>Другие услуги</h3><div class="w-links">' + l([('/services/diagnostics/', 'Диагностика авто'), ('/services/parts/', 'Запчасти из Китая'), ('/services/maintenance/', 'ТО'), ('/services/repair/', 'Ремонт')])
             + '</div><h3>Марки, с которыми работаем</h3><div class="w-links">' + l([(f'/brands/{b}/', nm) for b, nm in MARKI]) + '</div>', s)
t = blok(t, 'Перелинковка', linki)
head, body = t.split('</head>', 1)
old_t = re.search(r'<title>(.*?)</title>', head)[1]; old_d = re.search(r'<meta name="description" content="(.*?)">', head)[1]
def ld(m):
    d = json.loads(m[2])
    for g in d['@graph']:
        if g['@type'] == 'BreadcrumbList': g['itemListElement'][-1].update(name=H1, item=SITE + u)
        if g['@type'] == 'Service': g.update(name=H1, serviceType=MENU, description=DESC, url=SITE + u)
        if g['@type'] == 'FAQPage': g['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]
    return m[1] + json.dumps(d, ensure_ascii=False) + m[3]
head = z(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, head)
seo = {'title': TITLE, 'description': DESC, 'h1': H1, 'zapros': 'замена лобового стекла минск; лобовое стекло на электромобиль; лобовое стекло китайский автомобиль', 'schema': 'Service, FAQPage, BreadcrumbList', 'links': ['/services/diagnostics', '/services/parts']}
head = z(r'(id="w-seo">).*?(</script>)', lambda m: m[1] + json.dumps(seo, ensure_ascii=False) + m[2], head)
head = head.replace(old_t, TITLE).replace(old_d, DESC).replace(f'{SITE}/services/{PP}/', SITE + u)
head = z(r'(property="og:image" content=").*?"', lambda m: f'{m[1]}{SITE}/img/hero/{IMG}"', head)
i = body.index('<main'); j = body.index('</main>'); assert PP not in body[i:j] and PP not in head
wr(f'services/{SL}/index.html', head + '</head>' + body)

# ---------- меню, подвал, раздел услуг, карты ----------
row = f'<a class="mg-row" href="{P}/services/{SL}/" data-pane="s-{SL}"><span>{MENU}</span><i aria-hidden="true">›</i></a>'
def menu(s, f):
    if f'data-pane="s-{SL}"' in s: return s
    s = z(r'<a class="mg-row"[^>]*data-pane="s-repair">.*?</a>', lambda m: m[0] + row, s)
    pane = re.search(rf'<div class="mg-pane" id="s-{PP}".*?<div class="mg-act">.*?</div></div>', s, re.S)[0]
    p2 = z(r'<h3>.*?</h3><p class="mg-desc">.*?</p>', f'<h3>{MENU}</h3><p class="mg-desc">{T(OPIS)}</p>', pane.replace(PP, SL)); s = s.replace(pane, pane + p2, 1)
    s = z(r'(Услуги <small>)(\d+)(</small>)', lambda m: f'{m[1]}{int(m[2]) + 1}{m[3]}', s)
    i = s.index('<footer'); return s[:i] + z(rf'<a href="{P}/services/repair/">[^<]*</a>', lambda m: m[0] + f'<a href="{P}/services/{SL}/">{MENU}</a>', s[i:])
js = rd('app.js')
if "'Лобовое стекло'" not in js: js = z(r'var BF_USL = \{\n', lambda m: m[0] + "    'Лобовое стекло': 'на замену лобового стекла',\n", js)
wr('app.js', js); ver = hashlib.md5(js.encode()).hexdigest()[:8]
for f in sorted(R.rglob('*.html')):
    q = f.relative_to(R).parts
    if q[0] in SKIP: continue
    s = f.read_text(encoding='utf-8')
    if 'class="mg-row"' not in s: continue
    s = re.sub(r'(app\.js\?v=)\w+', lambda m: m[1] + ver, menu(s, '/'.join(q)))
    if q == ('services', 'index.html') and f'/services/{SL}/">{MENU}</a></h3>' not in s:
        s = blok(s, 'Оборудование и запчасти', lambda x: z(rf'<article class="w-card"><h3><a href="{P}/services/parts/">.*?</article>', lambda m: m[0] + f'<article class="w-card"><h3><a href="{P}/services/{SL}/">{MENU}</a></h3><p>{T(OPIS)}</p></article>', x))
    if q == ('sitemap', 'index.html') and f'/services/{SL}/">/' not in s:
        s = z(rf'<tr><td><a href="{P}/services/{PP}/">.*?</tr>', lambda m: m[0] + f'<tr><td><a href="{P}/services/{SL}/">/services/{SL}</a></td><td>Услуга</td><td>{H1}</td></tr>', s)
    wr('/'.join(q), s)
x = rd('sitemap.xml')
if SL not in x: wr('sitemap.xml', z(rf'  <url><loc>{SITE}/services/{PP}/</loc>.*?</url>\n', lambda m: m[0] + m[0].replace(PP, SL), x))
print('лобовое стекло: файлов изменено', n, '| кадр', IMG)
