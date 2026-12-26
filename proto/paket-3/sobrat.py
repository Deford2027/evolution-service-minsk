#!/usr/bin/env python3
"""Пакет 3: хабы 36 марок /brands/<марка>/ (Артём 25–26.12.2026: «только хабы, на главную не ставить»).
Запуск: python3 -I proto/paket-3/sobrat.py <корень>  – репо или снимок боевого. Повторный запуск безопасен.
Образец – brands/dongfeng/index.html самого корня: шапка, подвал и общие блоки берутся оттуда."""
import datetime, hashlib, html, json, pathlib, re, shutil, sys
TUT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(TUT))
from marki import M
R = pathlib.Path(sys.argv[1]).resolve(); B = R / 'brands'
SRC = pathlib.Path.home() / 'Downloads/Deford/gemini-hero'; GEN = SRC / 'marki-13'
OBR = (B / 'dongfeng/index.html').read_text(encoding='utf-8')
P = re.search(r'<p class="w-crumbs"><a href="([^"]*)">', OBR).group(1).rstrip('/')      # '' в бою, /evolution-service-minsk на показе
SITE = 'https://evolutioncarservice.com'
TIP = {'э': 'электромобиль', 'г': 'гибрид', 'эг': 'электромобиль или гибрид'}
USL = [('maintenance', 'ТО'), ('diagnostics', 'Диагностика'), ('high-voltage-battery', 'Батарея'), ('repair', 'Ремонт'), ('brakes', 'Тормоза'),
       ('suspension', 'Подвеска'), ('electric-drive', 'Редуктор и мотор'), ('windshield-replacement', 'Лобовое стекло'), ('air-conditioning', 'Кондиционер'), ('oil-change', 'Замена масла'), ('parts', 'Запчасти'), ('pandora-alarm', 'Pandora'),
       ('software-update', 'Прошивка'), ('russification', 'Русификация'), ('apps', 'Приложения'), ('sim-internet', 'SIM и интернет')]
NOVYE = {'electric-drive', 'windshield-replacement'}      # услуги, которых в корне может ещё не быть
RUS = {'russification', 'apps', 'sim-internet', 'software-update'}
CSS = ('<style id="mk-hub">.mk-hub .w-card p{margin:0}.mk-hub{display:grid;gap:20px}'
       '.mk-last{grid-column:span var(--s)}@media (max-width:767px){.mk-hub .w-grid{grid-template-columns:1fr}.mk-last{grid-column:span var(--sm)}}'
       '@media (min-width:768px){.hero--in::after{background:linear-gradient(90deg,rgba(0,0,0,.88) 0%,rgba(0,0,0,.74) 38%,rgba(0,0,0,.12) 72%)}}</style>\n')
e = html.escape
def kadr(x): return (GEN / f'model-{x["foto"][4:]}.webp') if x['foto'].startswith('GEN:') else SRC / (x['foto'] + '.webp')
# марка без своего кадра на сайт не едет: ни страницы, ни ссылок. Чужую машину не ставим. --bez-foto – только для пробы вёрстки
NET = [] if '--bez-foto' in sys.argv else [x['slug'] for x in M if not kadr(x).is_file()]
M = [x for x in M if x['slug'] not in NET]

def sekc(name):
    m = re.search(r'<section class="[^"]*"[^>]*data-name="' + re.escape(name) + r'".*?</section>', OBR, re.S)
    assert m, f'нет блока {name}'; return m.group(0)

def karta(items, cols, m2=2):
    """Без дыр в последнем ряду: берём число колонок, на которое делится, иначе растягиваем последнюю карточку."""
    k = len(items)
    if cols == 4: cols = next((c for c in (4, 5, 3) if k % c == 0), 4)
    s, sm = (cols - k % cols) % cols + 1, 2 if m2 == 2 and k % 2 else 1
    if s > 1 or sm > 1: items = [*items[:-1], items[-1].replace('<article class="w-card">', f'<article class="w-card mk-last" style="--s:{s};--sm:{sm}">', 1)]
    return f'<div class="w-grid" style="--cols:{cols};--cols-m:{m2}">' + ''.join(items) + '</div>'

def stranica(x):
    n, u = x['name'], f'{SITE}/brands/{x["slug"]}/'
    gib = any('г' in t for _, t, _ in x['modeli']); tolko_e = not gib
    title = f'Сервис {n} в Минске: ТО, ремонт и диагностика'
    spis = [a for a, _, _ in x['modeli']]
    chto = 'электромобилей' if tolko_e else ('гибридов' if all(t == 'г' for _, t, _ in x['modeli']) else 'электромобилей и гибридов')
    desc = f'Техническое обслуживание и ремонт {chto} {n} ({x["ru"]}) в Минске: ' + ', '.join(spis)
    while len(desc) > 158: spis.pop(); desc = desc.split(': ')[0] + ': ' + ', '.join(spis)
    desc += '.'
    h1 = f'Сервис {n} в Минске'; img = f'brand-{x["slug"]}.webp'
    faq = [(f'Вы официальный дилер {n}?', 'Нет, мы независимый сервис. Работаем с машинами, которые привезли из Китая.' if x['slug'] != 'evolute' else 'Нет, мы независимый сервис электромобилей и гибридов.')] + x['faq']
    t = OBR
    # --- head
    t = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(title)}</title>', t, count=1, flags=re.S)
    for k in ('name="description"', 'property="og:description"'):
        t, c = re.subn(rf'(<meta {k} content=")[^"]*', lambda m: m[1] + e(desc), t); assert c == 1, k
    t, c = re.subn(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(title), t); assert c == 1
    t = t.replace(SITE + '/img/hero/brand-dongfeng.webp', f'{SITE}/img/hero/{img}')
    gl = t.find('</head>'); t = t[:gl].replace(SITE + '/brands/dongfeng/', u) + t[gl:]
    def seo(m):
        d = json.loads(m[2]); assert 'dongfeng' in m[2].lower()
        for k in d:
            if k == 'title': d[k] = title
            elif k == 'description': d[k] = desc
            elif k == 'h1': d[k] = h1
            elif k == 'zapros': d[k] = f'сервис {n}; ремонт {n}; то {n}; обслуживание {n} минск'
            elif k == 'links': d[k] = ['/services/maintenance', '/services/diagnostics', '/services/parts']
            elif isinstance(d[k], str): d[k] = d[k].replace('Dongfeng', n).replace('dongfeng', x['slug'])
        return m[1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + m[3]
    t, c = re.subn(r'(<script[^>]*id="w-seo"[^>]*>)(.*?)(</script>)', seo, t, count=1, flags=re.S); assert c == 1, 'w-seo'
    def ld(m):
        d = json.loads(m[2])
        for g in d['@graph']:
            if g['@type'] == 'BreadcrumbList': g['itemListElement'][2].update(name=h1, item=u)
            if g['@type'] == 'FAQPage': g['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]
        return m[1] + json.dumps(d, ensure_ascii=False) + m[3]
    t, c = re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, t, count=1, flags=re.S); assert c == 1, 'ld'
    t = t.replace('</head>', CSS + '</head>', 1)
    # --- main
    hero = sekc('Первый экран')
    hero = hero.replace('brand-dongfeng.webp', img).replace('width="1920" height="1080"', 'width="1672" height="941"')
    hero = re.sub(r'<h1>.*?</h1>\s*<p class="w-chips">.*?</p>\s*<p>.*?</p>\s*<ul>.*?</ul>', lambda _:
        f'<h1>{e(h1)}</h1>\n    <p><b>Техническое обслуживание и ремонт {e(n)} в Минске</b></p>\n    <p>{e(x["lid"])}</p>', hero, count=1, flags=re.S)
    hero = hero.replace('Dongfeng', e(n))
    assert f'<h1>{e(h1)}</h1>' in hero
    # на телефоне лид длинный – карточки моделей сразу под первым экраном
    mod = [f'<article class="w-card"><h3>{e(a)}</h3><p>{e(o)}, {TIP[tp]}</p></article>' for a, tp, o in x['modeli']]
    s_mod = (f'<section class="w-block" data-n="2" data-name="Модели" data-question="Обслуживаете мою {e(n)}?" data-next="Что важно знать о машине?" data-proof="список моделей с приводом">\n'
             f'  <div class="w-wrap w-stack"><h2>Какие {e(n)} мы обслуживаем</h2>{karta(mod, 4 if len(mod) > 3 else max(2, len(mod)))}'
             + (f'<p class="w-hint">Берём электромобили и гибриды. Бензиновые и дизельные {e(n)} не обслуживаем.</p>' if x['benzin'] else '<p class="w-hint">Нет вашей модели в списке? Назовите её при записи, и мы ответим, возьмёмся ли.</p>')
             + '</div>\n</section>')
    vaz = [f'<article class="w-card"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a, b in x['vazhno']]
    s_vaz = (f'<section class="w-block" data-n="3" data-name="Что важно в сервисе" data-question="Что важно знать о машине?" data-next="Что делаете на {e(n)}?" data-proof="устройство машин марки">\n'
             f'  <div class="w-wrap w-stack mk-hub"><h2>Что важно при обслуживании {e(n)}</h2>{karta(vaz, 3, 1)}</div>\n</section>')
    us = []
    for k, w in USL:
        if (k == 'oil-change' and tolko_e) or (k in RUS and not x['rus']): continue
        if not (R / 'services' / k / 'index.html').is_file():
            assert k in NOVYE, k; continue
        us.append(f'<article class="w-card"><h3><a href="{P}/services/{k}/">{w} {e(n)}</a></h3><span class="w-price">цена по запросу</span></article>')
    s_us = (f'<section class="w-block" data-n="4" data-name="Услуги марки" data-question="Что делаете на {e(n)}?" data-next="Почему сюда, а не к дилеру или в обычный сервис?" data-proof="услуги со ссылками" data-mob="lenta">\n'
            f'  <div class="w-wrap w-stack"><h2>ТО и ремонт {e(n)}: что делаем</h2>{karta(us, 4)}'
            + ('<p class="w-hint">Русификация и приложения зависят от модели и версии прошивки. Что доступно для вашей машины, скажем до начала работ.</p>' if x['rus'] else '') + '</div>\n</section>')
    poch = sekc('Почему сюда').replace('Видим все блоки Dongfeng.', 'Подключаемся к блокам машины и читаем ошибки до того, как что-то разбирать.')
    fq = [f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(faq)]
    s_faq = re.sub(r'<div class="w-faq__cols">.*</div></div></div>', lambda _: '<div class="w-faq__cols"><div class="w-faq__col">' + ''.join(fq[::2]) + '</div><div class="w-faq__col">' + ''.join(fq[1::2]) + '</div></div></div>', sekc('FAQ'), flags=re.S)
    assert s_faq.count('<details') == len(faq)
    s_dg = []
    if 'data-name="Диагностика авто"' in OBR:
        d = sekc('Диагностика авто').replace('/services/diagnostics/dongfeng/', '/services/diagnostics/').replace('О диагностике Dongfeng', 'О диагностике')
        s_dg = [d]
    blok = [hero, s_mod, s_vaz, s_us, sekc('Плашка диагностики'), poch, sekc('Живые фото работ'), sekc('Текстовые отзывы'), sekc('Цена не вырастет без согласия'), *s_dg, s_faq, sekc('Форма и контакт')]
    a, b = t.index('<main'), t.index('</main>'); a = t.index('>', a) + 1
    telo = '\n\n' + '\n'.join(blok).replace('Dongfeng', e(n)) + '\n'
    for i, blk in enumerate(('Почему сюда', 'Живые фото работ', 'Текстовые отзывы', 'Цена не вырастет без согласия', 'Диагностика авто', 'FAQ', 'Форма и контакт'), 5):
        telo = re.sub(r'data-n="[^"]*"( data-name="' + blk + '")', rf'data-n="{i}"\1', telo)
    assert 'ongfeng' not in telo, x['slug']
    t = t[:a] + telo + t[b:]
    # баннер
    f = kadr(x)
    if not f.is_file(): f = SRC / (M[0]['foto'] + '.webp')
    shutil.copyfile(f, R / 'img/hero' / img)
    d = B / x['slug']; d.mkdir(exist_ok=True); (d / 'index.html').write_text(t, encoding='utf-8')
    return title

T = {x['slug']: stranica(x) for x in M}

# раздел «Марки»: ссылки на новые хабы под выбором марки. На главную не ставим
f = B / 'index.html'; t = f.read_text(encoding='utf-8')
t = re.sub(r'<section class="w-block" data-n="2а".*?</section>\n', '', t, flags=re.S)
def kart(x):
    ms = ', '.join(a for a, _, _ in x['modeli'][:3])
    return f'<article class="w-card"><h3><a href="{P}/brands/{x["slug"]}/">Сервис {e(x["name"])}</a></h3><p>{e(ms)}</p></article>'
MIR3 = ', '.join([n for n in ('Tesla', 'BMW', 'Toyota', 'Volkswagen', 'Lexus') if n in {x['name'] for x in M}][:3])
blok = ('<section class="w-block" data-n="2а" data-name="Другие марки" data-question="Моей марки нет в списке?" data-next="Как записаться?" data-proof="марки со ссылками">\n'
        '  <div class="w-wrap w-stack"><h2>Другие электромобили и гибриды из Китая</h2>' + karta([kart(x) for x in M if not x['mir']], 4) +
        '</div>\n</section>\n<section class="w-block" data-n="2а" data-name="Мировые марки" data-question="А мировые марки из Китая берёте?" data-next="Как записаться?" data-proof="марки со ссылками">\n  <div class="w-wrap w-stack">'
        f'<h2>{MIR3} и другие марки из Китая</h2><p>Мировые марки выпускают в Китае свои электромобили. Обслуживаем электрические и гибридные модели, бензиновые не берём.</p>' + karta([kart(x) for x in M if x['mir']], 4) + '</div>\n</section>\n')
t = re.sub(r'<style id="mk-last">.*?</style>\n', '', t).replace('</head>', '<style id="mk-last">.mk-last{grid-column:span var(--s)}@media (max-width:767px){.mk-last{grid-column:span var(--sm)}}</style>\n</head>', 1)
i = t.index('data-name="Марки"'); i = t.index('</section>', i) + len('</section>\n')
t = t[:i] + blok + t[i:]
vsego = len([d for d in B.iterdir() if (d / 'index.html').is_file()])      # папок марок = хабов
t, c = re.subn(r'Обслуживаем\s\d+\sмодел\w+\s\d+\sмар\w+|Обслуживаем электромобили и гибриды \d+ мар\w+', f'Обслуживаем электромобили и гибриды {vsego} ' + ('марки' if vsego % 10 == 1 and vsego % 100 != 11 else 'марок'), t); assert c, 'строка со счётом марок'
f.write_text(t, encoding='utf-8')

# карта сайта для людей
f = R / 'sitemap/index.html'; t = f.read_text(encoding='utf-8')
m = re.search(r'<tr><td><a href="[^"]*/brands/dongfeng/">.*?</tr>', t, re.S); assert m, 'строка карты'
for x in M: t = re.sub(r'<tr><td><a href="[^"]*/brands/' + x['slug'] + r'/">.*?</tr>', '', t, flags=re.S)
m = re.search(r'<tr><td><a href="[^"]*/brands/dongfeng/">.*?</tr>', t, re.S)
row = []
for x in M:
    r = m.group(0).replace('/brands/dongfeng', '/brands/' + x['slug'])
    tds = re.findall(r'<td>.*?</td>', r, re.S); r = r.replace(tds[-1], f'<td>{e(T[x["slug"]])}</td>'); assert 'ongfeng' not in r, r; row.append(r)
f.write_text(t[:m.end()] + ''.join(row) + t[m.end():], encoding='utf-8')

# sitemap.xml
f = R / 'sitemap.xml'; t = f.read_text(encoding='utf-8'); den = datetime.date.today().isoformat()
for x in M:
    u = f'{SITE}/brands/{x["slug"]}/'
    if f'<loc>{u}</loc>' not in t:
        t = t.replace('</urlset>', f'  <url><loc>{u}</loc><lastmod>{den}</lastmod><priority>0.7</priority></url>\n</urlset>')
f.write_text(t, encoding='utf-8')
print(f'хабов {len(T)}, самый длинный title {max(map(len, T.values()))}')
if NET: print('БЕЗ КАДРА, не собраны:', ', '.join(NET))
