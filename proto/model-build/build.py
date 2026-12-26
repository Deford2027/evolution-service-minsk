#!/usr/bin/env python3
"""Сборщик страниц моделей /brands/<марка>/<модель>/ боевого репо (с 25.12.2026).

Старый генератор (proto/sborka.mjs в репо прототипа) разошёлся с боевым сайтом,
поэтому новая страница собирается из живой страницы-образца той же марки:
шапка, подвал, отзывы и общие блоки берутся как есть, а первый экран, состав ТО,
особенности, вопросы и перелинковка строятся из паспорта модели.

Паспорта: ~/Sites/evolution-service-minsk/data/pasporta/modeli/<марка>-<slug>.json
Партия:   proto/model-build/partiya-<дата>.json – список имён паспортов.

Запуск:   python3 -I proto/model-build/build.py proto/model-build/partiya-2026-12-25.json
Повторный запуск безопасен: страницы пересобираются, ссылки в хабах и картах не дублируются.
После сборки: python3 -I proto/model-build/vorota.py <марка>/<slug> …
"""
import html, json, os, pathlib, re, sys

# KOREN – собрать не в репо, а на снимке боевого (26.12.2026); префикс Pages и noindex берутся из самого корня
ROOT = pathlib.Path(os.environ.get('KOREN') or pathlib.Path(__file__).resolve().parents[2])
PASP = pathlib.Path.home() / 'Sites/evolution-service-minsk/data/pasporta/modeli'
PFX = '/evolution-service-minsk' if 'href="/evolution-service-minsk/services/"' in (ROOT / 'index.html').read_text(encoding='utf8') else ''
SITE = 'https://evolutioncarservice.com'
SAMPLE = {'zeekr': '001', 'byd': 'han', 'faw': 'nat', 'deepal': 's07', 'voyah': 'dream', 'changan': 'qiyuan-q05',
          'geely': 'galaxy-starship-7', 'xiaomi': 'yu7', 'dongfeng': 'aeolus-huge', 'lixiang': 'l7'}
GO = '<span class="go"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M17 17V7H7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
OIL = ('<article class="w-card"><h3><a href="{href}">Замена масла</a></h3><p>Замена масла в двигателе, генераторе и редукторах '
       'по регламенту производителя.</p><span class="w-price">цена по запросу</span></article>')
E = html.escape
NB = '\xa0'


def T(s):
    """Типограф как на живых страницах: неразрывный пробел перед тире, после коротких слов и чисел."""
    s = s.replace(' –', NB + '–')
    return re.sub(r'(?<![\w-])([А-Яа-яЁё]{1,3}|\d[\d.,]*) (?=\S)', lambda m: m.group(1) + NB, s)


def V(s):  # видимый текст страницы
    return T(E(s))


def N(p):  # шаблон поиска, терпимый к неразрывным пробелам образца
    return p.replace(' ', '[ \xa0]')


def num(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def sub1(pat, rep, s, flags=re.S):
    out, n = re.subn(pat, lambda m: rep(m) if callable(rep) else rep, s, count=1, flags=flags)
    assert n == 1, f'не нашёл в образце: {pat[:70]}'
    return out


def sec(main, name):
    m = re.search(r'<section[^>]*data-name="' + re.escape(name) + r'"[^>]*>.*?</section>', main, re.S)
    assert m, f'в образце нет секции «{name}»'
    return m.group(0)


class Model:
    def __init__(self, p):
        self.p = p
        self.bs, self.slug, self.brand, self.model = p['brand_slug'], p['slug'], p['brand'], p['model']
        self.full, self.short, self.ru = f"{p['brand']} {p['model']}", p['short'], p['ru']
        self.pt = [x.strip() for x in p['powertrain'].split(',')]
        self.ice = any(x in ('phev', 'erev', 'hev', 'mhev') for x in self.pt)
        self.pure = not self.ice or self.pt == ['erev']  # чистый электро или только с генератором – батарея в первом экране
        self.href = f'{PFX}/brands/{self.bs}/{self.slug}/'
        # первый экран – только баннер ЭТОЙ модели (25.12.2026: стояло фото марки, у Zeekr 9X был 7X). Нет файла – не собираем.
        # Готовые баннеры: ~/Downloads/Deford/gemini-hero/*/final/ и Google Диск «Deford Студия / Клиентская папка / Сервисы»
        self.foto = f'model-{self.bs}-{self.slug}.webp'
        assert (ROOT / 'img/hero' / self.foto).is_file(), f'нет баннера модели img/hero/{self.foto}'
        self.url = f'{SITE}/brands/{self.bs}/{self.slug}/'
        t = f'Ремонт и ТО {self.full} в Минске: цены, диагностика, запись'
        self.title = t if len(t) <= 62 else f'Ремонт и ТО {self.full} в Минске: цены'
        chto = 'плановое ТО, замена масла, диагностика, батарея, русификация' if self.ice else 'плановое ТО, диагностика, батарея, русификация'
        self.desc = f'Ремонт и техническое обслуживание {self.full} ({self.ru}) в Минске: {chto}.'
        self.h1 = f'Ремонт и техническое обслуживание (ТО) {self.full} в Минске'

    @property
    def tip(self):  # подпись в хабе марки – теми же словами, что у старых моделей
        w = {'bev': 'электромобиль', 'phev': 'гибрид', 'erev': 'электромобиль с бензиновым генератором'}
        return ' или '.join(w[x] for x in self.pt)

    @property
    def kwh(self):
        v = [b['kwh'] for b in self.p['battery']]
        return num(min(v)) if min(v) == max(v) else f'{num(min(v))}–{num(max(v))}'

    def faq(self):
        p, s, out = self.p, self.short, [(x['q'], x['a']) for x in self.p['faq']]
        if self.ice:
            dvig = p['generator']
            kak = 'работает как генератор, но обслуживается как обычный бензиновый' if self.pt == ['erev'] else 'требует того же ухода, что и на обычной машине'
            ogov = '' if len(self.pt) == 1 else ' У электрической версии этого пункта нет.'
            out.append((f'Нужно ли менять масло в двигателе {s}?',
                        f'Да. В машине стоит {dvig}: он {kak} – масло и фильтры меняются по пробегу и по сроку.{ogov} Интервал для вашей версии назовём по VIN.'))
        bat = p.get('battery_text') or ('Батарея ' + self.kwh + ' кВт·ч' + ('' if len(p['battery']) == 1 else ' – зависит от версии'))
        out.append((f'Какая батарея стоит на {s} и можно ли её отремонтировать?',
                    f'{bat}. Сначала диагностика: смотрим состояние батареи и ошибки. Если неисправен отдельный модуль, меняем его, а не батарею целиком.'))
        if p.get('zapas'):
            out.append((f'Какой запас хода у {s} и что делать, если он упал?',
                        f'По данным производителя: {p["zapas"]}. Если реальный запас хода заметно меньше и дело не в морозе, проверяем батарею диагностикой.'))
        if p.get('air_suspension') in ('all', 'part'):
            out.append((f'Вы обслуживаете пневмоподвеску {s}?',
                        f'Да. {p["air_text"]}. Проверяем герметичность контуров, компрессор и датчики уровня кузова; ремонт – после диагностики, цену называем заранее.'))
        out.append((f'Можно ли русифицировать {s}?',
                    'Зависит от версии и года выпуска. Пришлите VIN – скажем, что доступно для вашей машины, и назовём цену до начала работ.'))
        out.append(('Какая гарантия на работы и запчасти?', 'Гарантия действует на выполненные работы и на наши прошивки.'))
        return out

    def osob(self):
        p, li = self.p, [self.p['powertrain_text']]
        if p.get('battery_text'):
            li.append(p['battery_text'])
        else:
            li += [f"Батарея {num(b['kwh'])} кВт·ч" + (f" ({b['versions']})" if b['versions'] else '') for b in p['battery']]
        if p.get('drive') and 'привод' not in p['powertrain_text'].lower(): li.append('Привод ' + p['drive'])
        if p.get('air_text'): li.append(p['air_text'])
        if p.get('platform'): li.append(p['platform'][0].upper() + p['platform'][1:])
        if p.get('body'): li.append('Кузов – ' + p['body'])
        if p.get('dims'):
            d = p['dims']; li.append(f'Габариты: длина {d[0]} мм, ширина {d[1]} мм, высота {d[2]} мм, колёсная база {d[3]} мм')
        li += list(p.get('razmery') or [])
        if p.get('massa'): li.append(f"Масса {p['massa']} кг")
        if p.get('zapas'): li.append('Запас хода по данным производителя: ' + p['zapas'])
        if p.get('zaryad'): li.append('Зарядка: ' + p['zaryad'])
        li.append('Годы выпуска: ' + p['years'])
        return li + list(p.get('extra') or [])

    def to_list(self):
        p, li = self.p, []
        if self.ice:
            li.append(f'Двигатель – {p["generator"]}: масло, масляный и воздушный фильтры, свечи' + ('' if len(self.pt) == 1 else ' – у версии с бензиновым мотором'))
        li.append('Салонный фильтр и осмотр: тормоза, подвеска, пыльники, уровни жидкостей')
        li.append('Тормозная жидкость и охлаждающая жидкость батареи и силовой электроники')
        li.append('Масло редуктора' + (' – у полноприводной версии редукторов два' if 'полный' in (p.get('drive') or '') and not self.ice else ''))
        if p.get('air_suspension') in ('all', 'part'):
            li.append('Пневмоподвеска: герметичность контуров, компрессор, датчики уровня кузова')
        li.append(f'Высоковольтные разъёмы и корпус батареи ({self.kwh} кВт·ч), считывание ошибок всех блоков')
        return li


def build(m, batch):
    S = (ROOT / 'brands' / m.bs / SAMPLE[m.bs] / 'index.html').read_text(encoding='utf8')
    h0, m0 = S.find('</head>'), S.find('<main')
    m1 = S.find('</main>') + len('</main>')
    head, pre, main, post = S[:h0], S[h0:m0], S[m0:m1], S[m1:]
    s_full = re.search(N(r'<h1>Ремонт и техническое обслуживание \(ТО\) (.*?) в Минске</h1>'), main).group(1)
    s_short = re.search(N(r'<b>ТО (.*?)</b>'), main).group(1)

    def ren(s):  # через метки: новое имя может содержать имя образца (Han → Han L)
        s = s.replace(s_full, '\x00F\x00')
        if s_short != s_full:
            s = re.sub(r'(?<![\w/-])' + re.escape(s_short) + r'(?![\w-])', '\x00S\x00', s)
        return s.replace('\x00F\x00', m.full).replace('\x00S\x00', m.short)

    def links(s):  # «услуга/марка/модель» образца → уровень марки
        return re.sub(r'(/services/[a-z-]+/' + m.bs + r')/[a-z0-9-]+/', r'\1/', s)

    # --- первый экран
    tipy = {('bev',): 'Электромобиль', ('phev',): 'Гибрид', ('erev',): 'Электромобиль с бензиновым генератором',
            ('bev', 'phev'): 'Электромобиль или гибрид', ('bev', 'erev'): 'Электромобиль или электромобиль с бензиновым генератором'}
    lead = f'{tipy[tuple(m.pt)]}: обслуживаем по регламенту производителя, запчасти подбираем по VIN.'
    if m.p['recalls']:
        god = re.search(r'\.(20\d\d)', m.p['recalls'][0]['text']).group(1)
        lead += f' Про отзывную кампанию {god} года – подробно ниже.'
    li = [T('<li><b>Плановое ТО</b> – по регламенту производителя, цену назовём до начала работ</li>')]
    if m.pure: li.append(T(f'<li><b>Батарея {m.kwh} кВт·ч</b> – чиним по модулю, а не меняем целиком</li>'))
    if m.ice: li.append(T('<li><b>Замена масла</b> – в двигателе и редукторах, по регламенту производителя</li>'))
    li.append(T('<li><b>Запчасти</b> – напрямую из Китая, доставка под заказ</li>'))
    hero = ren(sec(main, 'Первый экран'))
    hero = sub1(r'<img class="hero__img"[^>]*>', f'<img class="hero__img" src="../../../img/hero/{m.foto}" width="1672" height="941" alt="{E(m.full)} в автосервисе" fetchpriority="high">', hero)
    hero = sub1(r'(<p class="w-crumbs">.*/ )[^/<]*(</p>)', lambda x: x.group(1) + E(m.model) + x.group(2), hero)
    hero = sub1(r'(</h1>).*?(<p class="w-trust")', lambda x: f'{x.group(1)}\n    \n    <p>{V(lead)}</p>\n    <ul>{"".join(li)}</ul>\n    \n    {x.group(2)}', hero)
    hero = sub1(r'data-proof="[^"]*"', 'data-proof="баннер этой модели; тип привода и батарея из паспорта модели, рейтинг"', hero)

    # --- услуги
    usl = links(ren(sec(main, 'Услуги на модели')))
    est = re.search(r'<article class="w-card"><h3><a href="[^"]*/services/oil-change/[^"]*">.*?</article>', usl, re.S)
    if m.ice and not est:
        usl = sub1(r'(<article class="w-card"><h3><a href="[^"]*/services/diagnostics/[^"]*">.*?</article>)', lambda x: x.group(1) + OIL.format(href=f'{PFX}/services/oil-change/{m.bs}/'), usl)
    if not m.ice and est:
        usl = usl.replace(est.group(0), '')

    # --- цены, плашка, диагностика
    ceny = ren(sec(main, 'Прайс на модель'))
    ceny = sub1(N(r'<p class="w-title">Сколько стоит обслуживать [^<]*</p>'), '<p class="w-title">Сколько стоит обслуживание</p>', ceny)
    plashka = ('<section class="w-block w-cta-strip" data-n="3а" data-name="Плашка" data-question="С чего начать, если не знаю, что нужно машине?" data-proof="блок диагностики ниже">\n'
               '  <div class="w-wrap"><div class="w-cta"><p>' + T('Не знаете, что нужно машине? Начните с диагностики – причину и цену назовём до начала работ.') + '</p>'
               '<a class="btn btn--green w-btn" href="#zapis">' + T('Записаться на диагностику') + '</a></div></div>\n</section>')
    diag = ren(sec(main, 'Диагностика'))
    diag = sub1(N(r'Проверяем ошибки, батарею(, двигатель)? и электронику'), T('Проверяем ошибки, батарею, двигатель и электронику' if m.ice else 'Проверяем ошибки, батарею и электронику'), diag)
    diag = sub1(N(r'<p>У [^<]{2,40}? много блоков'), T('<p>У модели много блоков'), diag)

    # --- регламент: таблицы интервалов нет, пока производитель и сервис её не дали – показываем состав ТО по типу привода
    r0 = ren(sec(main, 'Регламент ТО'))
    r_open = re.match(r'<section[^>]*>', r0).group(0)
    r_open = sub1(r'data-proof="[^"]*"', 'data-proof="состав ТО по типу привода и батарее из паспорта; интервалы производителя – запросить"', r_open)
    regl = (f'{r_open}\n  <div class="w-wrap w-stack"><h2 class="w-kicker">{V("Плановое обслуживание и техобслуживание " + m.full)}</h2>'
            '<p class="w-title">' + T('Какое ТО нужно на вашем пробеге') + '</p>'
            '<p class="w-lead">' + T('Интервалы – по регламенту производителя для вашей версии и года выпуска. Точный список работ на ваш пробег назовём по VIN.') + '</p>'
            '<p>' + T('Что проверяем и меняем на ТО:') + '</p>'
            f'<ul>{"".join(f"<li>{V(x)}</li>" for x in m.to_list())}</ul>'
            '<div class="w-actions"><a class="btn btn--line w-btn ghost" href="#zapis">' + T('Узнать, что менять на моём пробеге') + '</a></div></div>\n</section>')

    # --- особенности
    o0 = ren(sec(main, 'Особенности модели'))
    o_open = re.sub(r' data-mob="[^"]*"', '', re.match(r'<section[^>]*>', o0).group(0))
    items = m.osob()
    cards = ''.join(f'<article class="w-card"><h3>Отзывная кампания</h3><p>{V(r["text"])}</p></article>' for r in m.p['recalls'])
    if cards: o_open = o_open[:-1] + ' data-mob="lenta">'
    ul = ''.join(f'<li>{V(x.rstrip("."))}</li>' for x in items)
    ul = (f'<ul class="w-fold-ul">{ul}</ul><button class="btn btn--line w-more" type="button" onclick="this.previousElementSibling.classList.add(\'open\');this.remove()">Показать все пункты ({len(items)})</button>'
          if len(items) >= 7 else f'<ul>{ul}</ul>')
    osob = (f'{o_open}\n  <div class="w-wrap w-stack"><h2 class="w-kicker">Особенности сервиса {E(m.full)}</h2><p class="w-title">{T("Что важно знать владельцу")}</p>{ul}'
            + (f'<div class="w-grid" style="--cols:3;--cols-m:1">{cards}</div>' if cards else '') + '</div>\n</section>')

    # --- общие блоки образца
    pochemu, foto, forma = ren(sec(main, 'Почему сюда')), ren(sec(main, 'Живые фото работ')), ren(sec(main, 'Форма и контакт'))
    pl8 = ren(sec(main, 'Плашка'))
    pl8 = sub1(N(r'<p>Нужно то же на ваш[а-я]* [^?]*\?'), T('<p>Нужно то же на вашей машине?'), pl8)
    otz = sec(main, 'Текстовые отзывы')  # настоящие отзывы – дословно

    # --- вопросы
    qa = m.faq()
    f0 = ren(sec(main, 'FAQ'))
    cols = ['', '']
    for i, (q, a) in enumerate(qa):
        cols[i % 2] += f'<details><summary>{V(q)}</summary><p>{V(a)}</p></details>'
    faq = (re.match(r'<section[^>]*>', f0).group(0) + '\n  <div class="w-wrap w-stack w-faq">\n'
           f'  <h2>{T("Что спрашивают владельцы")}</h2><div class="w-faq__cols"><div class="w-faq__col">{cols[0]}</div><div class="w-faq__col">{cols[1]}</div></div></div>\n</section>')

    # --- перелинковка: все модели марки, старые и из партии
    p0 = sec(main, 'Перелинковка')
    hub = (ROOT / 'brands' / m.bs / 'index.html').read_text(encoding='utf8')
    sosedi = re.findall(r'<article class="w-card"><h3><a href="(' + PFX + r'/brands/' + m.bs + r'/[^"]*)">([^<]*)</a></h3>', hub)
    sosedi += [(x.href, x.full) for x in batch if x.bs == m.bs and x.href not in [h for h, _ in sosedi]]
    a = ''.join(f'<a href="{h}">{V("Ремонт и ТО " + html.unescape(n))}</a>' for h, n in sosedi if h != m.href)
    perel = (re.match(r'<section[^>]*>', p0).group(0) + '\n  <div class="w-wrap w-stack">\n'
             f'  <h2>{T("У вас другая модель?")}</h2><div class="w-links">{a}<a href="{PFX}/brands/{m.bs}/">Весь сервис {E(m.brand)}</a></div></div>\n</section>')

    new_main = '<main>\n\n' + '\n'.join([hero, usl, ceny, plashka, diag, regl, osob, pochemu, foto, pl8, otz, faq, forma, perel]) + '\n\n</main>'

    # --- голова
    hd = head
    hd = sub1(r'<title>.*?</title>', f'<title>{E(m.title)}</title>', hd)
    hd = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(m.desc)}">', hd)
    seo = json.loads(re.search(r'<script type="application/json" id="w-seo">(.*?)</script>', hd, re.S).group(1))
    sp = m.p['spros']
    seo.update(title=m.title, description=m.desc, h1=m.h1,
               zapros=f'ремонт {m.full}; то {m.full}; техобслуживание {m.full}; диагностика {m.full}; {m.ru}. Спрос: Минск {sp["minsk"]} в мес. (Wordstat, 06.12.2026), Беларусь {sp["by"]} в мес. (25.12.2026) – интерес к модели',
               links=sorted({re.sub(r'^(/services/[a-z-]+/' + m.bs + r')/.*', r'\1', x) for x in seo.get('links', [])} | ({f'/services/oil-change/{m.bs}'} if m.ice else set())))
    hd = sub1(r'(<script type="application/json" id="w-seo">).*?(</script>)', lambda x: x.group(1) + json.dumps(seo, ensure_ascii=False, separators=(',', ':')) + x.group(2), hd)
    hd = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{m.url}">', hd)
    hd = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(m.title)}">', hd)
    hd = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(m.desc)}">', hd)
    hd = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{m.url}">', hd)
    hd = sub1(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}/img/hero/{m.foto}">', hd)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', hd, re.S).group(1))
    for g in ld['@graph']:
        if g['@type'] == 'BreadcrumbList':
            g['itemListElement'][-1].update(name=m.h1, item=m.url)
        if g['@type'] == 'FAQPage':
            g['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]
    hd = sub1(r'(<script type="application/ld\+json">).*?(</script>)', lambda x: x.group(1) + json.dumps(ld, ensure_ascii=False) + x.group(2), hd)
    assert not PFX or 'noindex, nofollow' in hd  # в репо страница закрыта; строку снимает vykladka.sh при выкладке в бой

    page = hd + pre + new_main + post
    # --- самопроверка: имя образца осталось только в отзывах и в списке соседей
    # (вопросы не проверяем: в них модель законно сравнивается с соседней, например Han L и Han)
    chk = re.sub(r'<script type="application/ld\+json">.*?</script>', '', hd, flags=re.S) + new_main.replace(otz, '').replace(perel, '').replace(faq, '')
    chk = chk.replace(m.full, '').replace(m.short, '')
    for bad in {s_full, s_short}:
        hit = re.search(r'(?<![\w/-])' + re.escape(bad) + r'(?![\w-])', chk)
        assert not hit, f'{m.bs}/{m.slug}: осталось имя образца «{bad}»: …{chk[max(0, hit.start() - 60):hit.end() + 40]}…'
    assert 'Осенняя акция' not in new_main and m.foto in new_main and 'model-' + m.bs not in new_main.replace(m.foto, '') and f'brand-{m.bs}.webp' not in new_main
    out = ROOT / 'brands' / m.bs / m.slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf8')
    return out


def plural(n):
    return 'модель' if n % 10 == 1 and n % 100 != 11 else 'модели' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'моделей'


def obnovit_spiski(batch):
    """Ссылки на новые страницы: хаб марки, выбор марки и модели, соседи, карта сайта (HTML и XML)."""
    log = []
    # 1. хаб марки – сетка «Какие … мы обслуживаем»
    for bs in sorted({m.bs for m in batch}):
        f = ROOT / 'brands' / bs / 'index.html'; t = f.read_text(encoding='utf8'); n = 0
        s = sec(t, 'Модели'); s2 = s
        for m in [x for x in batch if x.bs == bs]:
            if f'href="{m.href}"' in s2: continue
            i = s2.rfind('</article>') + len('</article>')
            s2 = s2[:i] + f'<article class="w-card"><h3><a href="{m.href}">{E(m.full)}</a></h3><p>{T(m.tip)}</p></article>' + s2[i:]; n += 1
        t2 = t.replace(s, s2)
        # первый экран хаба: число моделей – по страницам, кнопки моделей – добрать до шести
        k = len(list((ROOT / 'brands' / bs).glob('*/index.html')))
        t2, kn = re.subn(r'(<p>Обслуживаем )\d+([ \xa0])модел[а-я]+', lambda x: f'{x.group(1)}{k}{x.group(2)}{plural(k)}', t2, count=1)
        assert kn == 1, f'{f}: не найден счётчик моделей'
        ch = re.search(r'<p class="w-chips">(.*?)</p>', t2, re.S)
        if ch:
            c = ch.group(1)
            for m in [x for x in batch if x.bs == bs]:
                if c.count('<a ') >= 6: break
                if f'href="{m.href}"' not in c: c += f' <a href="{m.href}">{E(m.model)}</a>'
            t2 = t2[:ch.start(1)] + c + t2[ch.end(1):]
        if t2 != t: f.write_text(t2, encoding='utf8'); log.append(f'хаб {bs}: +{n}, моделей {k}')
    # 2. выбор марки и модели (одинаковый блок на /brands/ и в хабах)
    for f in [ROOT / 'brands/index.html']:  # на страницах услуг свой набор ссылок – их не трогаем
        t = f.read_text(encoding='utf8'); n = 0
        if 'mk-models' not in t: continue
        for m in batch:
            if f'<a class="mk-m" href="{m.href}"' in t: continue
            last = list(re.finditer(r'<a class="mk-m" href="' + PFX + r'/brands/' + m.bs + r'/[^"]*">.*?</a>', t, re.S))[-1]
            t = t[:last.end()] + f'<a class="mk-m" href="{m.href}"><span>{E(m.brand)}</span><b>{E(m.model)}</b>{GO}</a>' + t[last.end():]
            lr = list(re.finditer(r'<a class="mk-m mk-r" href="' + PFX + r'/brands/' + m.bs + r'/[^"]*" data-q="[^"]*" hidden>(<span class="mk-rl">.*?</span>)<b>.*?</a>', t, re.S))[-1]
            q = f'{m.brand} {m.model} {m.p["alias"]}'.lower()
            t = t[:lr.end()] + f'<a class="mk-m mk-r" href="{m.href}" data-q="{E(q)}" hidden>{lr.group(1)}<b>{E(m.model)}</b>{GO}</a>' + t[lr.end():]; n += 1
        if n:
            for bs in {m.bs for m in batch}:
                k = len(set(re.findall(r'<a class="mk-m" href="(' + PFX + r'/brands/' + bs + r'/[^"]*)"', t)))
                t = re.sub(r'(Обслуживаем )\d+(\xa0)модел[а-я]+( ' + re.escape(next(m.brand for m in batch if m.bs == bs)) + r':)', lambda x: f'{x.group(1)}{k}{x.group(2)}{plural(k)}{x.group(3)}', t)
            vsego = len(set(re.findall(r'<a class="mk-m" href="([^"]*)"', t)))
            t = re.sub(r'(Обслуживаем )\d+(\xa0)модел[а-я]+( \d+\xa0марок)', lambda x: f'{x.group(1)}{vsego}{x.group(2)}{plural(vsego)}{x.group(3)}', t)
            f.write_text(t, encoding='utf8'); log.append(f'выбор модели {f.parent.name}: +{n}')
    # 3. блок «У вас другая модель?» на старых страницах марки
    novye = {m.href for m in batch}
    for f in sorted(ROOT.glob('brands/*/*/index.html')):
        bs = f.parts[-3]; href = f'{PFX}/brands/{bs}/{f.parts[-2]}/'
        if href in novye or bs not in {m.bs for m in batch}: continue
        t = f.read_text(encoding='utf8'); s = sec(t, 'Перелинковка'); s2 = s
        for m in [x for x in batch if x.bs == bs]:
            if f'href="{m.href}"' in s2: continue
            hub = f'<a href="{PFX}/brands/{bs}/">'
            assert hub in s2, f'{f}: нет ссылки на хаб в перелинковке'
            s2 = s2.replace(hub, f'<a href="{m.href}">{V("Ремонт и ТО " + m.full)}</a>' + hub)
        if s2 != s: f.write_text(t.replace(s, s2), encoding='utf8'); log.append(f'соседи {bs}/{f.parts[-2]}')
    # 4. карта сайта для людей
    f = ROOT / 'sitemap/index.html'; t = f.read_text(encoding='utf8'); n = 0
    for m in batch:
        if f'href="{m.href}"' in t: continue
        last = list(re.finditer(r'<tr><td><a href="' + PFX + r'/brands/[^"]*">[^<]*</a></td><td>Лендинг модели</td><td>[^<]*</td></tr>', t))[-1]
        t = t[:last.end()] + f'<tr><td><a href="{m.href}">/brands/{m.bs}/{m.slug}</a></td><td>Лендинг модели</td><td>{V(m.title)}</td></tr>' + t[last.end():]; n += 1
    if n: f.write_text(t, encoding='utf8'); log.append(f'sitemap/index.html: +{n}')
    # 5. sitemap.xml
    f = ROOT / 'sitemap.xml'; t = f.read_text(encoding='utf8'); n = 0
    den = pathlib.Path(sys.argv[1]).stem.replace('partiya-', '')
    for m in batch:
        if f'<loc>{m.url}</loc>' in t: continue
        t = t.replace('</urlset>', f'  <url><loc>{m.url}</loc><lastmod>{den}</lastmod><priority>0.6</priority></url>\n</urlset>'); n += 1
    if n: f.write_text(t, encoding='utf8'); log.append(f'sitemap.xml: +{n}')
    return log


if __name__ == '__main__':
    spisok = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf8'))
    batch = [Model(json.loads((PASP / f'{n}.json').read_text(encoding='utf8'))) for n in spisok]
    assert all(m.bs in SAMPLE for m in batch), 'у марки нет страницы-образца – сначала нужен хаб марки'
    for m in batch:
        print('собрана', build(m, batch).relative_to(ROOT))
    for line in obnovit_spiski(batch): print(line)
    print('страниц', len(batch), '– дальше: python3 -I proto/model-build/vorota.py', ' '.join(f'{m.bs}/{m.slug}' for m in batch[:2]), '…')
