#!/usr/bin/env python3
"""Пакет 4: страницы «услуга + модель» /services/<услуга>/<марка>/<модель>/ из stranicy.py.
Запуск: python3 -I proto/paket-4/sobrat.py <корень> – репо или снимок боевого. Повторный запуск безопасен.
Образец – страница этой услуги для марки в этом же корне: шапка, подвал, «что входит», «как проходит», форма."""
import datetime, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from stranicy import S
R = pathlib.Path(sys.argv[1]).resolve(); SITE = 'https://evolutioncarservice.com'; e = lambda t: html.escape(t, quote=False)
rd = lambda p: (R / p).read_text(encoding='utf-8'); n = 0
def wr(p, s):
    global n
    f = R / p; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists() or f.read_text(encoding='utf-8') != s: f.write_text(s, encoding='utf-8'); n += 1
def z(pat, new, s, c=1):
    s, k = re.subn(pat, lambda m: new(m) if callable(new) else new, s, count=c, flags=re.S); assert k, pat; return s
KOROT = {'high-voltage-battery': 'Батарея', 'software-update': 'Прошивка', 'oil-change': 'Замена масла', 'apps': 'Приложения', 'brakes': 'Тормоза', 'parts': 'Запчасти', 'maintenance': 'ТО', 'russification': 'Русификация'}
H1 = {'high-voltage-battery': 'Ремонт батареи {m} в Минске', 'software-update': 'Прошивка и обновление ПО {m} в Минске', 'oil-change': 'Замена масла {m} в Минске', 'apps': 'Установка приложений {m} в Минске', 'brakes': 'Ремонт тормозов {m} в Минске', 'parts': 'Запчасти {m} из Китая в Минске'}
NAZV = {}; SEST = {}
for x in S: SEST.setdefault((x['marka'], x['model']), []).append(x['usl'])
def imya(x):
    t = rd(f'brands/{x["marka"]}/{x["model"]}/index.html'); k = re.search(r'<p class="w-crumbs">(.*?)</p>', t, re.S)[1].split(' / ')
    ch = lambda q: html.unescape(re.sub(r'<[^>]+>', '', q)).replace('\xa0', ' ').strip()
    return f'{ch(k[-2])} {ch(k[-1])}', t
for x in S:
    U, b, m = x['usl'], x['marka'], x['model']; o = rd(f'services/{U}/{b}/index.html'); full, mt = imya(x)
    kr = re.search(r'<p class="w-crumbs">(.*?)</p>', o, re.S)[1]; M = kr.rsplit(' / ', 1)[1].strip(); mod = full[len(M):].strip(); assert full.startswith(M) and mod, full
    P = re.search(r'<a href="([^"]*)">Главная', kr)[1].rstrip('/'); u = f'/services/{U}/{b}/{m}/'; h1 = H1[U].format(m=full); title = x['title'].format(m=full); assert len(title) <= 60, (len(title), title)
    ru = re.search(r'name="description" content="[^"]*?\((.*?)\)', mt); desc = f'{h1.replace(" в Минске", "")}' + (f' ({ru[1]})' if ru else '') + f' в Минске. {x["lid"]}'
    if len(desc) > 165: desc = f'{h1}. {x["lid"]}'
    assert len(desc) <= 175, (len(desc), desc)
    faq = [x['faq'][0], (f'Сколько стоит {dict(zip(KOROT, ["ремонт батареи", "прошивка", "замена масла", "установка приложений", "ремонт тормозов", "доставка запчасти"]))[U]} {full}?', 'Зависит от версии машины и объёма работ. Точную цену назовём по телефону или после осмотра, до начала работ.'), *x['faq'][1:]]
    img = re.search(r'<img class="hero__img" src="\.\./\.\./\.\./([^"]*)"', mt)[1]
    head, body = o.split('</head>', 1); i = body.index('<main'); i = body.index('>', i) + 1; j = body.index('</main>'); mn = body[i:j]
    sek = dict((re.search(r'data-name="(.*?)"', s)[1], s) for s in re.findall(r'<section.*?</section>', mn, re.S))
    # --- первый экран: баннер этой модели
    s = sek['Первый экран']; s = z(r'(<img class="hero__img" src=")[^"]*("[^>]*? alt=")[^"]*', lambda k: f'{k[1]}../../../../{img}{k[2]}{full} в техцентре, Минск', s)
    s = z(r'( / )[^/<]*</p>\s*<h1>.*?</h1>', lambda k: f'{k[1]}<a href="{P}/services/{U}/{b}/">{M}</a> / {mod}</p><h1>{h1}</h1>', s); s = z(r'(</h1>\s*<p>).*?(</p>)', lambda k: k[1] + e(x['lid']) + k[2], s)
    s = z(r'(href="#zapis">[^<]*?)\s' + re.escape(M) + r'(</a>)', lambda k: f'{k[1]} {mod}{k[2]}', s); s = re.sub(r'data-next="[^"]*"', f'data-next="Чем эта работа на {mod} отличается?"', s, count=1)
    hero = s
    # --- особенности модели
    tab = ''
    if 'tab' in x:
        zag, a1, a2, rows = x['tab']; tab = f'<h3>{e(zag)}</h3><table class="w-table"><tr><th>{a1}</th><th>{a2}</th></tr>' + ''.join(f'<tr><td>{e(p)}</td><td>{e(q)}</td></tr>' for p, q in rows) + '</table>'
    osob = (f'<section class="w-block" data-n="2" data-name="Особенности на этой машине" data-question="Чем эта работа на {mod} отличается?" data-next="Мне это нужно сейчас?" data-proof="паспорт модели: устройство, регламент, слабые места">\n'
            f'  <div class="w-wrap w-stack"><h2>{KOROT[U]} {full}: что важно знать</h2>{tab}<ul>' + ''.join(f'<li>{e(q)}</li>' for q in x['osob']) + '</ul></div>\n</section>')
    # --- «китайских электромобилей и гибридов», «на Geely» → эта модель
    def kto(s):
        s = re.sub(r'(?:на\s)?китайских\sэлектромобил(?:ей|ях)\sи\sгибрид(?:ов|ах)', full, s); s = re.sub(r'владельцы\sэлектромобилей', f'владельцы {mod}', s)
        return re.sub(rf'Видим\sвсе\sблоки\s(?:машины|{re.escape(M)})\.', f'Видим все блоки {mod}.', s)
    def imen(s): return re.sub(r'(<h2[^>]*>)(.*?)(</h2>)', lambda k: k[1] + (k[2] if full in k[2] else re.sub(rf'\b{re.escape(M)}\b', full if 'Почему' not in k[2] else mod, k[2])) + k[3], kto(s), flags=re.S)
    kogda = z(r'<ul>.*?</ul>', '<ul>' + ''.join(f'<li>{e(q)}</li>' for q in x['kogda']) + '</ul>', imen(sek['Когда нужна']))
    vhod = imen(sek['Что вы получаете']).replace('/img/works/r3-podyemnik.webp', '/img/works/r4-mastera.webp')      # на r3 читается чужой номер
    k = [f'<details{" open" if q == 0 else ""}><summary>{e(a)}</summary><p>{e(c)}</p></details>' for q, (a, c) in enumerate(faq)]
    fq = z(r'<h2>.*?</h2>\s*<div class="w-faq__cols">.*</div></div></div>', f'<h2>Вопросы о {KOROT[U].lower() if U == "parts" else {"high-voltage-battery": "батарее", "software-update": "прошивке", "oil-change": "замене масла", "apps": "приложениях", "brakes": "тормозах"}[U]} {full}</h2><div class="w-faq__cols"><div class="w-faq__col">' + ''.join(k[::2]) + '</div><div class="w-faq__col">' + ''.join(k[1::2]) + '</div></div></div>', sek['FAQ'])
    fq = fq.replace(f'Вопросы о запчасти {full}', f'Вопросы о запчастях {full}')
    # --- ссылки: другие работы на этой модели и та же услуга на соседних
    est = [q for q in KOROT if q != U and (q in SEST[(b, m)] or (R / f'services/{q}/{b}/{m}/index.html').is_file())]
    l1 = f'<a href="{P}/brands/{b}/{m}/">Ремонт и ТО {full}</a>' + ''.join(f'<a href="{P}/services/{q}/{b}/{m}/">{KOROT[q]} {full}</a>' for q in est)
    sos = [(f'services/{U}/{y["marka"]}/{y["model"]}', imya(y)[0]) for y in S if y['usl'] == U and y is not x]
    for f in sorted((R / 'services' / U).glob('*/*/index.html')):
        a = '/'.join(f.relative_to(R).parts[:-1])
        if a != u.strip('/') and a not in dict(sos): sos.append((a, imya(dict(marka=f.parts[-3], model=f.parts[-2]))[0]))
    l2 = ''.join(f'<a href="{P}/{a}/">{KOROT[U]} {q}</a>' for a, q in sos if 'atlas-pro' not in a and 'monjaro' not in a) or f'<a href="{P}/services/{U}/{b}/">{KOROT[U]} {M}</a>'
    per = (f'<section class="w-block" data-n="11" data-name="Перелинковка" data-question="Что ещё можно сделать?" data-proof="соседние страницы с полным названием">\n  <div class="w-wrap w-stack">\n'
           f'  <h2>Что ещё сделать на {mod}</h2><h3>На этой модели</h3><div class="w-links">{l1}</div><h3>Та же услуга на других машинах</h3><div class="w-links">{l2}</div></div>\n</section>')
    cena = [sek['Цена не вырастет без согласия']] if 'Цена не вырастет без согласия' in sek else []
    foto = [sek['Живые фото работ']] if 'Живые фото работ' in sek else []
    blok = [hero, osob, kogda, vhod, imen(sek['Как проходит']), *foto, imen(sek['Почему сюда']), *cena, *([sek['Диагностика авто']] if 'Диагностика авто' in sek else []), fq, sek['Форма и контакт'], per]
    telo = '\n\n'.join(blok)
    # --- head
    st, sd = re.search(r'<title>(.*?)</title>', head)[1], re.search(r'<meta name="description" content="(.*?)">', head)[1]
    def ld(k):
        d = json.loads(k[2])
        for g in d['@graph']:
            if g['@type'] == 'BreadcrumbList': g['itemListElement'].append({'@type': 'ListItem', 'position': len(g['itemListElement']) + 1, 'name': h1, 'item': SITE + u})
            if g['@type'] == 'Service': g.update(name=h1, description=desc, url=SITE + u)
            if g['@type'] == 'FAQPage': g['mainEntity'] = [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': c}} for a, c in faq]
        return k[1] + json.dumps(d, ensure_ascii=False) + k[3]
    head = z(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, head)
    head = head.replace(st, title).replace(sd, desc)
    head = z(r'(<link rel="canonical" href=")[^"]*', lambda k: k[1] + SITE + u, head); head = z(r'(property="og:url" content=")[^"]*', lambda k: k[1] + SITE + u, head)
    head = z(r'(property="og:image" content=")[^"]*', lambda k: f'{k[1]}{SITE}/{img.split("?")[0]}', head)
    pol = body[:i] + '\n\n' + telo + '\n' + body[j:]
    dep = lambda s: re.sub(r'((?:src|href|srcset)=")\.\./\.\./\.\./(?!\.\./)', r'\1../../../../', s)      # на уровень глубже
    head = dep(head); pol = body[:i] and (dep(body[:i]) + '\n\n' + re.sub(r'((?:src|href)=")\.\./\.\./\.\./(?!\.\./)', r'\1../../../../', telo) + '\n' + dep(body[j:]))
    seo = json.dumps({'title': title, 'description': desc, 'h1': h1, 'zapros': f'{KOROT[U].lower()} {full.lower()}' + (f'; {KOROT[U].lower()} {ru[1].lower()}' if ru else ''), 'schema': 'Service, FAQPage, BreadcrumbList', 'links': [f'/services/{U}', f'/services/{U}/{b}', f'/brands/{b}/{m}']}, ensure_ascii=False)
    head += '<style id="um-hero">@media (min-width:768px){.hero--in::after{background:linear-gradient(90deg,rgba(0,0,0,.88) 0%,rgba(0,0,0,.74) 38%,rgba(0,0,0,.12) 72%)}}</style>\n'      # светлая машина под текстом
    s = z(r'(id="w-seo">).*?(</script>)', lambda k: k[1] + seo + k[2], head + '</head>' + pol)
    wr(u.strip('/') + '/index.html', s); NAZV[u] = title
    # --- ссылки на новую страницу: со страницы марки и со страницы модели
    t = rd(f'services/{U}/{b}/index.html')
    wr(f'services/{U}/{b}/index.html', re.sub(rf'(<section[^>]*data-name="Модели".*?</section>)', lambda k: k[1].replace(f'href="{P}/brands/{b}/{m}/"', f'href="{P}{u}"'), t, count=1, flags=re.S))
    t = rd(f'brands/{b}/{m}/index.html')
    pat = rf'(<section[^>]*data-name="Услуги на модели"(?:(?!</section>).)*?<h3><a href="){re.escape(P)}/services/{U}/(?:{b}/)?(?:{m}/)?"'
    if re.search(pat, t, re.S): t = z(pat, lambda k: f'{k[1]}{P}{u}"', t)
    elif f'class="w-hint" data-p4="{U}"' not in t:      # карточки такой услуги тут нет; тринадцатая карточка дала бы дыру в ряду, поэтому строка под сеткой
        t = z(r'(<section[^>]*data-name="Услуги на модели"(?:(?!</section>).)*)(</div>\s*</section>)', lambda k: f'{k[1]}<p class="w-hint" data-p4="{U}">Ещё для {mod}: <a href="{P}{u}">{ {"software-update": "прошивка и обновление ПО", "parts": "запчасти из Китая под заказ"}[U]}</a></p>{k[2]}', t)
    wr(f'brands/{b}/{m}/index.html', t)
t = rd('sitemap/index.html'); x = rd('sitemap.xml'); den = datetime.date.today().isoformat()
P = re.search(r'<tr><td><a href="([^"]*)/services/', t)[1]
for u, title in NAZV.items():
    t = re.sub(r'<tr><td><a href="[^"]*' + re.escape(u) + r'">.*?</tr>', '', t, flags=re.S)
rows = ''.join(f'<tr><td><a href="{P}{u}">{u.rstrip("/")}</a></td><td>Услуга + модель</td><td>{q}</td></tr>' for u, q in NAZV.items())
t = z(r'<tr><td><a href="[^"]*/services/oil-change/byd/song-plus/">.*?</tr>', lambda k: k[0] + rows, t); wr('sitemap/index.html', t)
for u in NAZV:
    if f'<loc>{SITE}{u}</loc>' not in x: x = x.replace('</urlset>', f'  <url><loc>{SITE}{u}</loc><lastmod>{den}</lastmod><priority>0.6</priority></url>\n</urlset>')
wr('sitemap.xml', x); print('страниц «услуга + модель»', len(NAZV), '| файлов изменено', n, '| самый длинный title', max(map(len, NAZV.values())))
