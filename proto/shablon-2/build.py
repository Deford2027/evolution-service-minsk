#!/usr/bin/env python3
"""Шаблон 2 страницы модели: факты модели вместо общих блоков.

Берёт боевую страницу brands/<марка>/<модель>/index.html и proto/shablon-2/<марка>-<модель>.json,
пишет вариант на показ varianty/<марка>-<модель>/index.html (на хостинг не идёт).
Отзывы, форма записи, фото работ, шапка и подвал берутся из боевой страницы без изменений.
Запуск: python3 -I proto/shablon-2/build.py zeekr-9x
"""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
if len(sys.argv) != 2:  # без аргумента – все модели, у которых есть данные
    import subprocess
    ks = sorted(f.stem for f in (ROOT / 'proto/shablon-2').glob('*.json'))
    bad = [k for k in ks if subprocess.run([sys.executable, '-I', __file__, k], stdout=subprocess.DEVNULL).returncode]
    print('собрано', len(ks) - len(bad), 'не собрано', bad); sys.exit(bool(bad))
key = sys.argv[1]
d = json.loads((ROOT / f'proto/shablon-2/{key}.json').read_text(encoding='utf8'))
src = (ROOT / f'brands/{d["brand"]}/{d["slug"]}/index.html').read_text(encoding='utf8')
P, N = '/evolution-service-minsk', d['full']
def e(x):
    # число с разрядами и единица измерения не рвутся на переносе строки
    x = re.sub(r'(?<=\d) (?=\d{3}\b)', '\u00a0', x)
    x = re.sub(r'\b(DOT) (?=\d)|\b(по) (?=VIN\b)', lambda m: (m[1] or m[2]) + '\u00a0', x)
    return html.escape(re.sub(r'(?<=\d) (?=(?:км|мм|кг|л|кВт|В|год|года)\b|°C)', '\u00a0', x))
a, b = src.index('<main>'), src.index('</main>')
head, main, tail = src[:a], src[a:b], src[b:]
secs = {}
for m in re.finditer(r'<section\b.*?</section>', main, re.S):
    n = re.search(r'data-name="([^"]*)"', m[0])[1]
    secs.setdefault(n, m[0])

def sub1(pat, new, t):
    t, k = re.subn(pat, lambda _: new, t, count=1, flags=re.S)
    assert k == 1, f'не нашёл: {pat[:60]}'
    return t

def ul(items, cls=''):
    return f'<ul{cls}>' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'

def table(rows, head):
    more = '' if len(rows) < 9 else f'<button class="btn btn--line w-more" type="button" onclick="this.previousElementSibling.classList.add(\'open\');this.remove()">Показать всё ({len(rows)})</button>'
    th = '<tr>' + ''.join(f'<th>{e(x)}</th>' for x in head) + '</tr>'
    return f'<div class="w-table-wrap{" w-fold" if more else ""}"><table class="w-table{" w-table--3" if len(head) > 2 else ""}">{th}' + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in rows) + f'</table></div>{more}'

def sec(name, q, body, id_='', cls='', extra=''):
    return f'<section class="w-block{cls}"' + (f' id="{id_}"' if id_ else '') + f' data-name="{e(name)}" data-question="{e(q)}"{extra}>\n  <div class="w-wrap w-stack">{body}</div>\n</section>'

def top(k):
    return (f'<h2 class="w-kicker">{e(k["kicker"])}</h2><p class="w-title">{e(k["title"])}</p>' if 'kicker' in k else f'<h2>{e(k["title"])}</h2>') + (f'<p class="w-lead">{e(k["lead"])}</p>' if k.get('lead') else '')

def cta(t, btn, href):
    return f'<section class="w-block w-cta-strip" data-name="Плашка">\n  <div class="w-wrap"><div class="w-cta"><p>{e(t)}</p><a class="btn btn--green w-btn" href="{href}">{e(btn)}</a></div></div>\n</section>'

hero = secs['Первый экран']
hero = sub1(r'(?<=</h1>)\s*<p>.*?</p>\s*<ul>.*?</ul>', f'\n    <p>{e(d["hero"]["p"])}</p>\n    <ul class="hero__fakty">' + ''.join(f'<li><b>{e(x)}</b> – {e(y)}</li>' for x, y in d['hero']['li']) + '</ul>', hero)

s = d['slabye']
slabye = sec('Слабые места', f'Что ломается на {N}?', top(s) + '<div class="w-grid" style="--cols:2;--cols-m:1">' + ''.join(f'<article class="w-card"><h3>{e(h)}</h3><p>{e(p)}</p><p><b>Что сделаем:</b> {e(x[0].lower() + x[1:])}</p></article>' for h, p, x in s['cards']) + '</div>', 'slabye')

form = re.search(r'<form\b.*?</form>', secs['Диагностика'], re.S)[0]
g = d['diag']
diag = sec('Диагностика', 'Как понять, что с машиной?', top(g) + f'<div class="w-two"><div class="w-stack">{ul(g["li"])}<p>{e(g["p"])}</p></div>{form}</div>', 'diagnostika')

t = d['to']
to = sec('Регламент ТО', 'Когда мне на ТО и что будут менять?', top(t) + table(t['rows'], t.get('head') or ['Пробег или срок', 'Что меняем']) + '<div class="w-actions"><a class="btn btn--line w-btn ghost" href="#zapis">Узнать, что менять на моём пробеге</a></div>', 'reglament')

z = d.get('zhidkosti')
zh = '' if not z else sec('Жидкости', 'Какое масло и сколько его нужно?', top(z) + table(z['rows'], ['Узел', 'Допуск', 'Объём']) + (f'<p>{e(z["note"])}</p>' if z.get('note') else ''), 'zhidkosti')

# услуги: частые для модели – карточками, остальные – ссылками
u = d['uslugi']
old = dict((n.replace('\xa0', ' '), h) for h, n in re.findall(r'<h3><a href="([^"]+)">([^<]*)</a>', secs['Услуги на модели']))
cards = ''.join(f'<article class="w-card"><h3><a href="{old[n]}">{n}</a></h3><p>{e(p)}</p><span class="w-price">цена по запросу</span></article>' for n, p in u['cards'])
rest = ''.join(f'<a href="{h}">{n}</a>' for n, h in old.items() if n not in dict(u['cards']))
usl = sec('Услуги на модели', f'Что именно делаете на {N}?', top(u) + f'<div class="w-grid" style="--cols:4;--cols-m:2">{cards}</div><div class="w-links">{rest}</div>', 'uslugi', extra=' data-mob="lenta"')

v = d['versii']
ver = sec('Особенности модели', 'Чем моя версия отличается?', top(v) + (table(v['rows'], v['head']) if v.get('rows') else '') + ul(v['li']))

n = len(d['faq']); half = (n + 1) // 2
qa = [f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in d['faq']]
faq = sub1(r'<div class="w-faq__cols">.*(?=</div>\s*</section>)', f'<div class="w-faq__cols"><div class="w-faq__col">{"".join(qa[:half])}</div><div class="w-faq__col">{"".join(qa[half:])}</div></div>', secs['FAQ'])

out = [hero, slabye, cta(*d['cta'][0], '#zapis'), diag, to, zh, cta(*d['cta'][1], '#zapis'), usl, ver,
       secs['Почему сюда'], secs['Живые фото работ'], secs['Текстовые отзывы'], faq, secs['Форма и контакт'], secs['Перелинковка']]
# ворота: название не чаще 12 раз – в общих блоках хватает «машины», имя остаётся в заголовках и данных модели
nm = '(?:' + '|'.join(re.escape(x).replace('\\ ', ' ') for x in sorted({N, html.escape(N), N.split(' ', 1)[-1]}, key=len, reverse=True)) + ')'
def bez_imeni(x):
    for pat, na in ((rf'Видим все блоки {nm}\.', 'Видим все блоки машины.'), (rf'Запишите {nm} на ТО', 'Запишитесь на ТО'),
                    (rf'Что подготовить: пробег {nm} и', 'Что подготовить: пробег и'), (rf'Почему владельцы {nm} выбирают нас', 'Почему выбирают нас')):
        x = re.sub(pat.replace(' ', r'[ \u00a0]'), na, x)
    return x
out = [bez_imeni(x) if x else x for x in out]
out = [re.sub(r' data-(?:n|next|proof)="[^"]*"', '', x) for x in out if x]

def ld(m):
    j = json.loads(m[1])
    for x in j.get('@graph', [j]):
        if x.get('@type') == 'FAQPage':
            x['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': w}} for q, w in d['faq']]
            ld.ok = True
    return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>'
ld.ok = False
page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, head, flags=re.S) + '<main>\n\n' + '\n'.join(out) + '\n' + re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, tail, flags=re.S)
assert ld.ok, 'нет FAQPage в разметке'
for prop in ('name="description"', 'property="og:description"'):
    page = sub1(r'(?<=<meta ' + prop + r' content=")[^"]*', e(d['description']), page)
page = page.replace('../../../', '../../')
assert 'name="robots" content="noindex' in page
import hashlib  # версия стилей – по живому файлу, чтобы браузер не держал старый
page = re.sub(r'stranicy\.css\?v=[0-9a-f]+', 'stranicy.css?v=' + hashlib.md5((ROOT / 'stranicy.css').read_bytes()).hexdigest()[:8], page)
f = ROOT / f'varianty/{key}/index.html'
f.parent.mkdir(exist_ok=True); f.write_text(page, encoding='utf8')
print(f, len(page))
