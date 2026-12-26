#!/usr/bin/env python3
"""Две новые услуги (Артём 26.12.2026): «Редуктор, электромотор, инвертор» (хаб + 11 марок), «Проверка перед покупкой»
(одна страница) и блок «Диагностика авто» на всех страницах, где его не было.
Запуск: python3 proto/novye-uslugi/sborka.py <корень>   – корень репо или снимок боевого.
Префикс Pages и noindex берутся из самого корня. Модели – только те, чья страница есть в этом корне.
Повторный запуск безопасен: свои страницы пересобирает, вставки не дублирует."""
import hashlib, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from dannye import *
R = pathlib.Path(sys.argv[1]).resolve()
SKIP = {'proto', 'varianty', 'otchety', 'kartochki', '.git', '.genimg', 'admin'}
P = '/evolution-service-minsk' if 'href="/evolution-service-minsk/services/"' in (R/'index.html').read_text() else ''
SITE = 'https://evolutioncarservice.com'
HV, DI = 'high-voltage-battery', 'diagnostics'
ed, pp = ED['slug'], PP['slug']
rd = lambda p: (R/p).read_text(encoding='utf-8')
def wr(p, s):
    f = R/p; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists() or f.read_text(encoding='utf-8') != s: f.write_text(s, encoding='utf-8'); return 1
    return 0
def nb(t):  # неразрывные: короткие предлоги и число с единицей
    t = re.sub(r'(?<![\w-])(в|и|к|с|у|о|а|на|по|до|за|от|из|не|но|то|мы|ни|со) (?=\S)', lambda m: m[1]+'\xa0', t, flags=re.I)
    return re.sub(r'(\d) (?=тыс|кВт|В\b|л\b|л\.с|км|года?\b|лет\b|%|вопрос)', '\\1\xa0', re.sub(r' –', '\xa0–', t))
esc = lambda t: html.escape(t, quote=False)
T = lambda t: nb(esc(t))

NAME = {}
for b in BRANDS:
    m = re.search(r'<p class="w-crumbs">.*?/ ([^<]+)</p>', rd(f'services/{HV}/{b}/index.html')); NAME[b] = m[1].strip()
def modeli(b):
    out = []
    for k, v in M[b].items():
        f = R/f'brands/{b}/{k}/index.html'
        if f.exists():
            out.append((k, re.search(r'<h1>Ремонт и техническое обслуживание \(ТО\) (.*?) в Минске</h1>', f.read_text().replace('\xa0', ' '))[1], *v))
    est = {p.parent.name for p in (R/f'brands/{b}').glob('*/index.html')}
    assert est <= set(M[b]), f'нет данных по приводу: {b} {est-set(M[b])}'
    return out

# ---------- блоки ----------
def hero(img, alt, crumbs, h1, polza, knopka, dalshe):
    return f'''<section class="hero hero--in w-block" data-n="1" data-name="Первый экран" data-question="Что получу, за сколько, как быстро?" data-next="{dalshe}" data-proof="паспорт услуги: цена, время, гарантия"><img class="hero__img" src="{img}" width="1672" height="941" alt="{alt}" fetchpriority="high"><div class="wrap"><div class="hero__txt hero__in"><p class="w-crumbs">{crumbs}</p><h1>{h1}</h1>
    
    <p>{T(polza)}</p>
    
    <table class="w-table"><tr><th>Цена</th><td>назовём до начала работ</td></tr><tr><th>Время</th><td>скажем при записи</td></tr>GAR</table>
    <p class="w-trust">Рейтинг на картах: 5,0 на <a href="https://yandex.by/maps/org/evolution_car_service/125002622708/reviews/" target="_blank" rel="noopener">Яндекс Картах</a>, 63 отзыва</p>
    <div class="w-actions"><a class="btn btn--green w-btn" href="tel:+375291358888">Позвонить в сервис</a><a class="btn btn--ghost w-btn ghost" href="#zapis">{knopka}</a></div>
    <p class="w-hint">Пр-т Машерова, 15/4, Минск</p></div></div></section>
'''
GAR = '<tr><th>Гарантия</th><td>12 месяцев на работы и прошивки</td></tr>'
def sec(n, name, q, nxt, proof, body, idd='', extra=''):
    return f'<section class="w-block"{f" id={chr(34)}{idd}{chr(34)}" if idd else ""} data-n="{n}" data-name="{name}" data-question="{q}"{f" data-next={chr(34)}{nxt}{chr(34)}" if nxt else ""} data-proof="{proof}"{extra}>\n  <div class="w-wrap w-stack">{body}</div>\n</section>\n'
def vhodit(kick, items, esche=()):
    c = ''.join(f'<article class="w-card"><img class="w-photo" src="{P}/img/{i}" alt="{a}" loading="lazy" data-zoom><h3>{T(h)}</h3><p>{T(t)}</p></article>' for h, t, i, a in items)
    return sec('3', 'Что вы получаете', 'Что именно получу?', 'Мне это нужно сейчас?', 'паспорт работы: что входит',
        f'<h2 class="w-kicker">{kick}</h2><p class="w-title">Что вы получаете</p><div class="w-grid" style="--cols:4;--cols-m:2">{c}</div>' + (f'<ul>{"".join(f"<li>{T(x)}</li>" for x in esche)}</ul>' if esche else ''), 'poluchaete', ' data-mob="lenta"')
def kogda(kick, tit, items):
    return sec('3а', 'Когда нужна', 'Мне это нужно сейчас?', 'Как это проходит? Не навредите машине?', 'паспорт работы: признаки',
        f'<h2 class="w-kicker">{kick}</h2><p class="w-title">{tit}</p><ul>{"".join(f"<li>{T(x)}</li>" for x in items)}</ul>')
def shagi(kick, tit, items, bez):
    li = ''.join(f'<li><b>Шаг {i}</b><span>{T(x)}</span></li>' for i, x in enumerate(items, 1))
    return sec('3б', 'Как проходит', 'Как это проходит? Не навредите машине?', 'Почему у вас?', 'паспорт работы: этапы и риски',
        f'<h2 class="w-kicker">{kick}</h2><p class="w-title">{tit}</p><ol class="w-steps" style="--cols:5">{li}</ol><p><b>Как бережём машину:</b> {T(bez)}</p>')
def faq(h, qa):
    cols = [qa[:(len(qa)+1)//2], qa[(len(qa)+1)//2:]]; o = ''
    for ci, c in enumerate(cols):
        o += '<div class="w-faq__col">' + ''.join(f'<details{" open" if ci == 0 and i == 0 else ""}><summary>{T(q)}</summary><p>{T(a)}</p></details>' for i, (q, a) in enumerate(c)) + '</div>'
    return f'<section class="w-block" id="faq" data-n="8" data-name="FAQ" data-question="Что ещё важно?" data-next="Как записаться?" data-proof="вопросы с ответами">\n  <div class="w-wrap w-stack w-faq">\n  <h2>{h}</h2><div class="w-faq__cols">{o}</div></div>\n</section>\n'
def links(h, groups):
    g = ''.join(f'<h3>{t}</h3><div class="w-links">{"".join(f"<a href={chr(34)}{P}{u}{chr(34)}>{x}</a>" for u, x in l)}</div>' for t, l in groups if l)
    return sec('11', 'Перелинковка', 'Что ещё можно сделать?', '', 'соседние страницы с полным названием', f'\n  <h2>{h}</h2>{g}')
def kusok(t, name):  # готовый блок из образца
    return re.search(r'<section\b[^>]*data-name="'+re.escape(name)+r'".*?</section>\n?', t, re.S)[0]

def stranica(obr, url, title, desc, h1, zapros, ls, img, crumbs_ld, service, qa, main):
    """Оболочка из образца: head, меню, подвал, скрипты – как у соседних страниц."""
    t = rd(obr)
    old_t = re.search(r'<title>(.*?)</title>', t)[1]; old_d = re.search(r'<meta name="description" content="(.*?)">', t)[1]
    old_u = re.search(r'<link rel="canonical" href="(.*?)">', t)[1]
    t = t[:t.index('<main>')] + '<main>\n\n' + main + '\n</main>' + t[t.index('</main>')+7:]
    head, body = t.split('</head>', 1)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)[1])
    org = next(x for x in ld['@graph'] if x['@type'] == 'AutoRepair')
    graph = [org, {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE+u} for i, (n, u) in enumerate(crumbs_ld, 1)]},
      {'@type': 'Service', 'name': h1, 'serviceType': service, 'description': desc, 'url': SITE+url, 'provider': {'@id': SITE+'/#org'}, 'areaServed': {'@type': 'City', 'name': 'Минск'}},
      {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]
    head = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1]+json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)+m[2], head, flags=re.S)
    seo = {'title': title, 'description': desc, 'h1': h1, 'zapros': zapros, 'schema': 'Service, FAQPage, BreadcrumbList', 'links': ls}
    head = re.sub(r'(id="w-seo">).*?(</script>)', lambda m: m[1]+json.dumps(seo, ensure_ascii=False)+m[2], head, flags=re.S)
    head = head.replace(old_t, title).replace(old_d, desc).replace(f'"{old_u}"', f'"{SITE+url}"')
    head = re.sub(r'(property="og:image" content=").*?"', lambda m: f'{m[1]}{SITE}/img/hero/{img}"', head)
    return wr(url.strip('/')+'/index.html', head+'</head>'+body)

def zapis(t, h, btn, podg):
    z = kusok(t, 'Форма и контакт')
    z = re.sub(r'<h2>.*?</h2>', f'<h2>{h}</h2>', z, count=1)
    z = re.sub(r'(id="zap-send"[^>]*>).*?(</button>)', lambda m: m[1]+btn+m[2], z)
    return re.sub(r'Что\sподготовить:.*?</p>', f'Что\xa0подготовить: {podg}</p>', z)

KR = f'<a href="{P}/">Главная</a> / <a href="{P}/services/">Услуги</a> / '
LD0 = [('Главная', '/'), ('Ремонт и обслуживание электромобилей и гибридов', '/services/')]
H1ED = 'Ремонт редуктора, электромотора и инвертора'
n = 0
# ---------- хаб привода ----------
t = rd(f'services/{HV}/index.html')
mk = kusok(t, 'Марки').replace(f'/services/{HV}/', f'/services/{ed}/').replace('Батарея: выберите марку', 'Редуктор и мотор: выберите марку').replace('Батарея ', 'Редуктор и мотор ')
qa = ED['faq'][:2] + ED_HUB_FAQ + ED['faq'][2:]
url = f'/services/{ed}/'
main = (hero('../../img/hero/remont.webp', 'Мастер работает с силовой частью электромобиля в техцентре', KR+ED['kroshka'], H1ED+' в\xa0Минске', ED['polza'], 'Записаться на проверку привода', 'Делаете на моей машине?').replace('GAR', GAR)
  + mk + vhodit('Что входит в ремонт редуктора, электромотора и инвертора', ED['vhodit']) + kogda('Когда нужен ремонт редуктора или электромотора', 'Когда пора', ED['kogda'])
  + shagi('Как проходит ремонт привода электромобиля', 'От записи до готовой машины', ED['shagi'], ED['berezhem'])
  + kusok(t, 'Почему сюда') + '\n' + kusok(t, 'Цена не вырастет без согласия') + faq('Вопросы о ремонте редуктора и мотора', qa)
  + zapis(t, 'Запишитесь на проверку привода', 'Записаться на проверку привода', 'модель, год и когда слышен шум или пропадает тяга.')
  + links('Рядом по теме', [('Другие услуги', [(f'/services/{DI}/', 'Диагностика авто'), ('/services/oil-change/', 'Замена масла'), (f'/services/{HV}/', 'Высоковольтная батарея'), (f'/services/{pp}/', 'Проверка перед покупкой')]),
      ('Статьи', [('/blog/maslo-v-reduktore-elektromobilya/', 'Масло в редукторе электромобиля'), ('/blog/zeekr-ogranichivaet-moshchnost/', 'Zeekr ограничивает мощность')])]))
n += stranica(f'services/{HV}/index.html', url, H1ED+' электромобиля в Минске', 'Гудит редуктор, рывки или пропала мощность у китайского электромобиля и гибрида? Найдём причину и починим узел. Цену называем до начала работ, на работы даём гарантию.',
  H1ED+' в Минске', 'ремонт редуктора электромобиля; вой редуктора; ремонт инвертора электромобиля; по маркам – страницы ниже', [f'/services/{ed}/{b}' for b in BRANDS], 'remont.webp', LD0+[(H1ED+' в Минске', url)], H1ED+' в Минске', qa, main)
# ---------- привод по маркам ----------
for b in BRANDS:
    N = NAME[b]; ob = f'services/{HV}/{b}/index.html'; t = rd(ob); url = f'/services/{ed}/{b}/'; ms = modeli(b); vv, bqa = B[b]
    qa = bqa + ED['faq']
    chips = ''.join(f'<a href="{P}/brands/{b}/{k}/">{nm}</a>' for k, nm, _, _ in ms)
    rows = ''.join(f'<tr><td><a href="{P}/brands/{b}/{k}/">{nm}</a></td><td><b>{T(a)}.</b> {T(c)}</td></tr>' for k, nm, a, c in ms)
    more = f'<button class="btn btn--line w-more" type="button" onclick="this.previousElementSibling.classList.add(\'open\');this.remove()">Показать всю таблицу ({len(ms)})</button>' if len(ms) > 3 else ''
    dr = [(f'/services/{s}/{b}/', f'{x} {N}') for s, x in ((DI, 'Диагностика'), ('repair', 'Ремонт'), (HV, 'Батарея'), ('oil-change', 'Замена масла'), ('maintenance', 'ТО'), ('parts', 'Запчасти')) if (R/f'services/{s}/{b}/index.html').exists()] + [(f'/services/{pp}/', 'Проверка перед покупкой')]
    main = (hero('../../../img/hero/remont.webp', f'Ремонт привода {N} в техцентре', KR+f'<a href="{P}/services/{ed}/">{ED["kroshka"]}</a> / {N}', f'{H1ED} {N} в\xa0Минске', ED['polza'], f'Записаться на проверку привода {N}', f'Делаете на моей {N}?').replace('GAR', GAR)
      + sec('2', 'Модели', f'Делаете на моей {N}?', 'Чем отличается работа на моей модели?', 'модели марки', f'<h2>Редуктор и электромотор {N}: модели</h2><p class="w-lead">{T(vv)}</p><div class="chips w-models">{chips}</div><p class="w-hint">Все услуги для {N} – на <a href="{P}/brands/{b}/">странице {N}</a>.</p>')
      + sec('2а', 'Отличия моделей', f'Чем отличается работа на разных {N}?', 'Что именно получу?', 'паспорта моделей: привод, регламент', f'<h2>Привод {N}: что стоит и что проверяем</h2><div class="w-table-wrap w-fold w-fold--3"><table class="w-table"><tr><th>Модель</th><th>Привод и что важно</th></tr>{rows}</table></div>{more}', extra=' data-mob="akkordeon"')
      + vhodit(f'Что входит в ремонт привода {N}', ED['vhodit']) + kogda(f'Когда нужен ремонт редуктора {N}', 'Когда пора', BK[b]+ED['kogda'])
      + shagi(f'Как проходит ремонт редуктора и электромотора {N}', 'От записи до готовой машины', ED['shagi'], ED['berezhem'])
      + kusok(t, 'Почему сюда') + '\n' + kusok(t, 'Цена не вырастет без согласия') + faq(f'Вопросы о редукторе и моторе {N}', qa)
      + zapis(t, f'Запишитесь на проверку привода {N}', 'Записаться на проверку привода', 'модель, год и когда слышен шум или пропадает тяга.')
      + links(f'Что ещё сделать на {N}', [(f'Другие услуги для {N}', dr)]))
    n += stranica(ob, url, f'Ремонт редуктора и электромотора {N} в Минске – масло, инвертор', f'Ремонт редуктора, электромотора и инвертора {N} ({RU[b]}) в Минске: гул, рывки, потеря мощности, замена масла. Цену называем до начала работ, на работы даём гарантию.',
      f'{H1ED} {N} в Минске', f'редуктор {N.lower()}; масло в редуктор {N.lower()}; ремонт электромотора {N.lower()}; инвертор {N.lower()}', [f'/services/{ed}', f'/brands/{b}'], 'remont.webp',
      LD0+[(H1ED+' в Минске', f'/services/{ed}/'), (f'{H1ED} {N} в Минске', url)], H1ED+' в Минске', qa, main)
# ---------- проверка перед покупкой ----------
t = rd(f'services/{HV}/index.html'); url = f'/services/{pp}/'
main = (hero('../../img/hero/blog-proverka-batarei.webp', 'Мастер проверяет электромобиль перед покупкой', KR+PP['kroshka'], PP['h1'].replace(' в Минске', ' в\xa0Минске'), PP['polza'], 'Записаться на проверку', 'Что именно проверите?').replace('GAR', '')
  + vhodit('Что входит в проверку электромобиля перед покупкой', PP['vhodit'], PP['esche']) + kogda('Когда нужна проверка авто перед покупкой', 'Проверьте машину до сделки, если', PP['kogda'])
  + shagi('Как проходит проверка электромобиля или гибрида', 'От звонка до решения о покупке', PP['shagi'], PP['berezhem'])
  + kusok(t, 'Почему сюда') + faq('Вопросы о проверке перед покупкой', PP['faq'])
  + zapis(t, 'Запишитесь на проверку перед покупкой', 'Записаться на проверку', 'марку, модель, год и когда продавец может приехать.')
  + links('Рядом по теме', [('Другие услуги', [(f'/services/{DI}/', 'Диагностика авто'), (f'/services/{HV}/', 'Высоковольтная батарея'), (f'/services/{ed}/', ED['menu']), ('/services/master-account/', 'Мастер-аккаунт'), ('/services/russification/', 'Русификация')]),
      ('Статьи', [('/blog/proverka-batarei-elektromobilya/', 'Проверка батареи электромобиля'), ('/blog/lixiang-s-probegom-pered-pokupkoy/', 'Lixiang с пробегом: что проверить'), ('/blog/voyah-s-probegom-pered-pokupkoy/', 'Voyah с пробегом: что проверить')])]))
n += stranica(f'services/{HV}/index.html', url, PP['title'], PP['desc'], PP['h1'], 'проверка электромобиля перед покупкой; проверка авто перед покупкой; проверка гибрида перед покупкой', [f'/services/{DI}', f'/services/{HV}', f'/services/{ed}'],
  'blog-proverka-batarei.webp', LD0+[(PP['h1'], url)], PP['h1'], PP['faq'], main)

# ---------- вставки по всему сайту ----------
STR = '<span class="go"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M17 17V7H7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
def posle(s, pat, vst, metka, gde=''):
    """Вставить vst после первого совпадения pat, если метки ещё нет."""
    if metka in s: return s
    m = re.search(pat, s, re.S)
    if not m: sys.exit(f'не нашёл место: {gde} – {pat[:80]}')
    return s[:m.end()] + vst + s[m.end():]
def menu(s, f):
    row = lambda sl, x: f'<a class="mg-row" href="{P}/services/{sl}/" data-pane="s-{sl}"><span>{x}</span><i aria-hidden="true">›</i></a>'
    s = posle(s, rf'<a class="mg-row"[^>]*data-pane="s-{DI}">.*?</a>', row(pp, PP['menu']), f'data-pane="s-{pp}"', f)
    s = posle(s, rf'<a class="mg-row"[^>]*data-pane="s-{HV}">.*?</a>', row(ed, ED['menu']), f'data-pane="s-{ed}"', f)
    pane = re.search(rf'<div class="mg-pane" id="s-{HV}".*?<div class="mg-act">.*?</div></div>', s, re.S)[0]
    p2 = pane.replace(f's-{HV}', f's-{ed}').replace(f'/services/{HV}/', f'/services/{ed}/')
    p2 = re.sub(r'<h3>.*?</h3><p class="mg-desc">.*?</p>', f'<h3>{ED["menu"]}</h3><p class="mg-desc">{T(ED["opis"])}</p>', p2)
    p3 = re.sub(r'<p class="mg-sub">.*?</p><div class="mg-brandrow">.*?</div>', '', pane, flags=re.S).replace(f's-{HV}', f's-{pp}').replace(f'/services/{HV}/', f'/services/{pp}/')
    p3 = re.sub(r'<h3>.*?</h3><p class="mg-desc">.*?</p>', f'<h3>{PP["menu"]}</h3><p class="mg-desc">{T(PP["opis"])}</p>', p3)
    s = posle(s, re.escape(pane), p2+p3, f'id="s-{ed}"', f)
    s = s.replace('Услуги <small>15</small>', 'Услуги <small>17</small>')
    i = s.index('<footer'); a, z = s[:i], s[i:]
    z = posle(z, rf'<a href="{P}/services/{DI}/">[^<]*</a>', f'<a href="{P}/services/{pp}/">{PP["menu"]}</a>', f'/services/{pp}/"', f)
    z = posle(z, rf'<a href="{P}/services/{HV}/">[^<]*</a>', f'<a href="{P}/services/{ed}/">{ED["menu"]}</a>', f'/services/{ed}/"', f)
    return a + z
def v_bloke(s, name, fn):
    m = re.search(r'<section\b[^>]*data-name="'+re.escape(name)+r'".*?</section>', s, re.S)
    return s if not m else s[:m.start()] + fn(m[0]) + s[m.end():]
prc = lambda sl, h, p: f'<a class="prc card" href="{P}/services/{sl}/"><div class="svc__top"><h3>{h}</h3>{STR}</div><p>{T(p)}</p><span class="prc__price">Цена по запросу</span></a>'
card = lambda u, h, p, st='': f'<article class="w-card"{st}><h3><a href="{P}{u}">{h}</a></h3><p>{T(p)}</p>'
CENA = '<span class="w-price">цена по запросу</span>'
def glavnaya(s):
    s = posle(s, rf'<a class="prc card" href="{P}/services/{HV}/">.*?</a>', prc(ed, ED['menu'], ED['opis'])+prc(pp, PP['menu'], PP['opis'])+prc('suspension', 'Ходовая и подвеска', 'Ремонт ходовой и пневмоподвески, амортизаторы, рычаги и сход-развал.'), f'<a class="prc card" href="{P}/services/{ed}/">', 'главная')
    s = re.sub(r'Замена масла, тормоза, подвеска и.ещё.5.работ\b', 'Замена масла, тормоза, кондиционер и ещё 3 работы', s)
    s = re.sub(r'<span>1 / 6(.{1,3}листайте.вбок)</span><i>(<b></b>){6}</i>', lambda m: f'<span>1 / 9{m[1]}</span><i>'+'<b></b>'*9+'</i>', s)
    assert '1 / 9' in s and 'ещё 3 работы' in s.replace('\xa0', ' '), 'главная: счётчик или подпись «ещё N работ» не обновились'
    return s
def hab(s):
    s = v_bloke(s, 'Ремонт', lambda x: posle(x, rf'<article class="w-card"><h3><a href="{P}/services/{HV}/">.*?</article>', card(f'/services/{ed}/', ED['menu'], ED['opis'])+'</article>', f'/services/{ed}/', 'хаб'))
    s = v_bloke(s, 'ТО и диагностика', lambda x: posle(x, r'.*</article>', card(f'/services/{pp}/', PP['menu'], PP['opis'], ' style="grid-column:1/-1"')+'</article>', f'/services/{pp}/', 'хаб'))
    return s if f'"/services/{ed}"' in s else s.replace(f'"/services/{HV}"', f'"/services/{HV}","/services/{ed}","/services/{pp}"', 1)
def marka(s, b):
    return v_bloke(s, 'Услуги марки', lambda x: posle(x, rf'<article class="w-card"><h3><a href="{P}/services/{HV}/{b}/">.*?</article>', f'<article class="w-card"><h3><a href="{P}/services/{ed}/{b}/">{ED["kratko"]} {NAME[b]}</a></h3>{CENA}</article>', f'/services/{ed}/{b}/', b))
def model(s, b, m):
    op = 'Мягкий гибрид: тягового мотора нет, у полного привода проверяем масло в редукторах.' if m == 'atlas-pro' else ED['opis']
    def fn(x):
        x = posle(x, rf'<article class="w-card"><h3><a href="{P}/services/{HV}/">.*?</article>', card(f'/services/{ed}/{b}/', ED['menu'], op)+CENA+'</article>'+card(f'/services/{pp}/', PP['menu'], PP['opis'])+CENA+'</article>', f'/services/{ed}/{b}/', f'{b}/{m}')
        if x.count('<article') == 11 and '/services/parts/' not in x:
            x = posle(x, r'.*</article>', card(f'/services/parts/{b}/', 'Запчасти из Китая', 'Подбираем по VIN и везём напрямую у поставщиков из Китая.')+CENA+'</article>', '/services/parts/', f'{b}/{m}')
        return x
    return v_bloke(s, 'Услуги на модели', fn)
def blog(s, sl):
    for x in BLOG.get(sl, []):
        k, _, b = x.partition(':')
        u, h, sp = (f'/services/{pp}/', PP['menu'], 'батарея, привод, ошибки') if k == 'pp' else (f'/services/{ed}/{b+"/" if b else ""}', ED['kratko']+(' '+NAME[b] if b else ''), 'гул, рывки, замена масла')
        s = v_bloke(s, 'Услуги по теме', lambda y: posle(y, r'.*<a class="bl-link".*?</a>(?=</div>)', f'<a class="bl-link" href="{P}{u}"><b>{h}</b><span>{sp}</span></a>', u+'"', sl))
    return s
def diag(s, parts):
    """Блок «Диагностика авто»: перед FAQ, нет FAQ – перед формой."""
    s = re.sub(r'<section class="w-block dg".*?</section>\n', '', s, flags=re.S)
    top = parts[0]
    if parts == ('index.html',) or top in ('404.html', 'privacy-policy', 'terms-of-use', 'sitemap') or parts[:2] == ('services', DI) or 'data-name="Диагностика"' in s or 'id="zapis"' not in s: return s
    b = next((x for x in parts[1:-1] if x in NAME), None) if top in ('services', 'brands') else None
    key = parts[1] if top == 'services' and len(parts) > 2 else '_marka' if b else '_blog' if top == 'blog' and len(parts) > 2 else '_'
    N = ' '+NAME[b] if b else ''
    u = f'{P}/services/{DI}/{b+"/" if b else ""}'
    bl = f'''<section class="w-block dg" data-n="7д" data-name="Диагностика авто" data-question="Как понять, что с машиной?" data-next="Что ещё важно?" data-proof="дилерское оборудование, цена до работ">
  <div class="w-wrap"><div class="w-two"><div class="w-stack"><h2>Диагностика авто{N}</h2><p>{T(DG.get(key, DG["_"]))}</p><p class="w-hint">{T('Дилерское оборудование. Цену назовём до начала работ.')}</p><div class="w-actions"><a class="btn btn--green w-btn" href="{u}">О диагностике{N}</a><a class="btn btn--line w-btn" href="#zapis">Записаться</a></div></div><img class="w-photo" src="{P}/img/diagnostika-avto.webp" width="1000" height="563" alt="Диагностика авто{N} на дилерском оборудовании в Минске" loading="lazy" data-zoom></div></div>
</section>
'''
    m = re.search(r'<section\b[^>]*id="faq"', s) or re.search(r'<section\b[^>]*id="zapis"', s)
    return s[:m.start()] + bl + s[m.start():]

# app.js: тема акции в окне по хлебной крошке
js = rd('app.js')
js = posle(js, r"var BF_USL = \{\n", f"    '{ED['kroshka']}': 'на ремонт редуктора и мотора', '{PP['kroshka']}': 'на проверку перед покупкой',\n", f"'{ED['kroshka']}'", 'app.js')
n += wr('app.js', js); ver = hashlib.md5(js.encode()).hexdigest()[:8]
for f in sorted(R.rglob('*.html')):
    q = f.relative_to(R).parts
    if q[0] in SKIP: continue
    s = o = f.read_text(encoding='utf-8')
    if 'class="mg-row"' not in s: print('без меню:', '/'.join(q)); continue
    s = menu(s, '/'.join(q)); s = re.sub(r'(app\.js\?v=)\w+', lambda m: m[1]+ver, s)
    if q == ('index.html',): s = glavnaya(s)
    if q == ('services', 'index.html'): s = hab(s)
    if q[0] == 'brands' and len(q) == 3 and q[1] in NAME: s = marka(s, q[1])
    if q[0] == 'brands' and len(q) == 4: s = model(s, q[1], q[2])
    if q[0] == 'blog' and len(q) == 3: s = blog(s, q[1])
    if q[0] == 'services' and len(q) > 3 and q[1] != ed and 'Другие услуги для' in s:
        s = v_bloke(s, 'Перелинковка', lambda x: posle(x, r'<h3>Другие услуги для\s[^<]*</h3><div class="w-links">.*?(?=</div>)', f'<a href="{P}/services/{ed}/{q[2]}/">{ED["kratko"]} {NAME[q[2]]}</a>', f'/services/{ed}/', '/'.join(q)))
    if q == ('sitemap', 'index.html'):
        tr = lambda u, k, h: f'<tr><td><a href="{P}{u}/">{u}</a></td><td>{k}</td><td>{h}</td></tr>'
        s = posle(s, rf'<tr><td><a href="{P}/services/{HV}/">.*?</tr>', tr(f'/services/{ed}', 'Хаб услуги', H1ED+' в Минске')
            + ''.join(tr(f'/services/{ed}/{b}', 'Услуга + марка', f'{H1ED} {NAME[b]} в Минске') for b in BRANDS) + tr(f'/services/{pp}', 'Услуга', PP['h1']), f'<td><a href="{P}/services/{ed}/">', 'карта')
    s = diag(s, q)
    if s != o: f.write_text(s, encoding='utf-8'); n += 1
x = rd('sitemap.xml')
u = lambda p: f'  <url><loc>{SITE}/services/{p}/</loc><lastmod>2026-12-26</lastmod><priority>0.6</priority></url>\n'
x = posle(x, rf'  <url><loc>{SITE}/services/{HV}/zeekr/</loc>.*?</url>\n', u(ed)+''.join(u(f'{ed}/{b}') for b in BRANDS)+u(pp), f'/services/{ed}/', 'sitemap.xml')
n += wr('sitemap.xml', x)
print('корень', R.name, '| префикс', P or 'нет', '| записано файлов', n)
