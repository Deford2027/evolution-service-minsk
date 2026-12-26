#!/usr/bin/env python3
"""Проверка сборки двух новых услуг. Запуск: proverka.py <корень> [корень с картинками]. Код 1 – есть замечания."""
import collections, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from dannye import BRANDS, ED, PP
R = pathlib.Path(sys.argv[1]).resolve(); I = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else R
SKIP = {'proto', 'varianty', 'otchety', 'kartochki', '.git', '.genimg', 'admin'}
ed, pp = ED['slug'], PP['slug']; bad = []; cov = collections.Counter(); bez = []
P = '/evolution-service-minsk' if 'href="/evolution-service-minsk/services/"' in (R/'index.html').read_text() else ''
def visible(t):
    t = t[t.find('<main'):t.find('</main>')]
    t = re.sub(r'<(script|style|header|footer|nav|form)\b.*?</\1>', ' ', t, flags=re.S)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', t)).split())
seen = {}
for f in R.rglob('*.html'):
    q = f.relative_to(R).parts
    if q[0] in SKIP: continue
    s = f.read_text(); n = '/'.join(q)
    for tag in ('section', 'div', 'article', 'a', 'p', 'button', 'details', 'ul', 'table', 'nav', 'main'):
        o, c = len(re.findall(rf'<{tag}\b', s)), s.count(f'</{tag}>')
        if o != c: bad.append(f'{n}: <{tag}> {o}/{c}')
    for u in set(re.findall(r'(?:href|src)="(/[^"#?]*)', s)):
        if P and not u.startswith(P): bad.append(f'{n}: адрес без префикса {u}'); continue
        rel = u[len(P):].strip('/')
        if u.startswith('//'): continue
        if rel in seen: ok = seen[rel]
        else:
            t = R/rel; ok = seen[rel] = (t/'index.html').exists() if u.endswith('/') else t.exists() or (I/rel).exists()
        if not ok: bad.append(f'{n}: битая ссылка {u}')
    if 'class="mg-row"' in s:
        for k in (f'data-pane="s-{ed}"', f'id="s-{ed}"', f'data-pane="s-{pp}"', f'id="s-{pp}"'):
            if s.count(k) != 1: bad.append(f'{n}: меню {k} – {s.count(k)}')
        c = re.search(r'Услуги <small>(\d+)</small>', s); r = len(set(re.findall(r'<a class="mg-row[^"]*"[^>]*data-pane="(s-[^"]+)"', s)))
        if not c or int(c[1]) != r or r < 17: bad.append(f'{n}: счётчик услуг {c and c[1]}, пунктов в меню {r}')
        ft = s[s.index('<footer'):]
        for k in (ed, pp):
            if ft.count(f'/services/{k}/"') != 1: bad.append(f'{n}: подвал {k}')
    ids = [x for x, c in collections.Counter(re.findall(r'\bid="([^"]+)"', s)).items() if c > 1]
    if ids and (ed in q or pp in q): bad.append(f'{n}: повтор id {ids}')
    m = s[s.find('<main'):s.find('</main>')]
    est = 'data-name="Диагностика авто"' in m or 'data-name="Диагностика"' in m or q[:2] == ('services', 'diagnostics')
    cov['диагностика есть' if est else 'нет'] += 1
    if not est: bez.append(n)
    if s.count('class="w-block dg"') > 1: bad.append(f'{n}: блок диагностики дважды')
    if 'body-repair' in s or re.search('кузовной ремонт', visible(s), re.I): bad.append(f'{n}: кузовной')
novye = [f'services/{ed}/index.html', f'services/{pp}/index.html'] + [f'services/{ed}/{b}/index.html' for b in BRANDS]
tit = collections.Counter(re.search(r'<title>(.*?)</title>', f.read_text())[1] for f in R.rglob('index.html') if f.relative_to(R).parts[0] not in SKIP)
for n in novye:
    s = (R/n).read_text(); v = visible(s); url = 'https://evolutioncarservice.com/'+n[:-10]
    if f'rel="canonical" href="{url}"' not in s or f'og:url" content="{url}"' not in s: bad.append(f'{n}: canonical/og')
    if s.count('<h1') != 1: bad.append(f'{n}: H1')
    t = re.search(r'<title>(.*?)</title>', s)[1]; d = re.search(r'name="description" content="(.*?)"', s)[1]
    if tit[t] > 1: bad.append(f'{n}: title повторяется')
    if len(t) > 72 or len(d) > 185: bad.append(f'{n}: длина title {len(t)}, description {len(d)}')
    if '—' in v or re.search(r'атаре[ияюе]\w* выберите|high-voltage-battery/"[^>]*>[^<]*едуктор', s): bad.append(f'{n}: тире/остаток образца')
    ld = json.loads(re.search(r'ld\+json">(.*?)</script>', s, re.S)[1])
    fq = next(x for x in ld['@graph'] if x['@type'] == 'FAQPage')['mainEntity']
    vis = [html.unescape(re.sub('<[^>]+>', '', x)).replace('\xa0', ' ') for x in re.findall(r'<summary>(.*?)</summary>', s)]
    if [x['name'] for x in fq] != vis: bad.append(f'{n}: FAQ в разметке не совпал с видимым')
    json.loads(re.search(r'id="w-seo">(.*?)</script>', s, re.S)[1])
    if re.search(r'type="checkbox"[^>]*checked', s): bad.append(f'{n}: галочка стоит заранее')
def shin(b, sv):
    s = (R/f'services/{sv}/{b}/index.html').read_text(); v = visible(s)
    nm = re.search(r'w-crumbs">.*?/ ([^<]+)</p>', s)[1]
    w = re.findall(r'\w+', v.replace(nm, 'X').lower()); return {' '.join(w[i:i+5]) for i in range(len(w)-4)}, v.count(nm)
for sv in (ed, 'high-voltage-battery'):
    sh = {b: shin(b, sv) for b in BRANDS}; out = []
    for b in BRANDS:
        k, c = max((len(sh[b][0] & sh[x][0])/len(sh[b][0]), x) for x in BRANDS if x != b); out.append(f'{b} {k:.0%}')
        if sv == ed and k > .8: bad.append(f'{b}: похоже на {c} на {k:.0%}')
    print(sv, 'сходство с ближайшей:', ', '.join(out))
print(dict(cov), 'без блока:', bez)
xml = (R/'sitemap.xml').read_text(); 
for n in novye:
    if xml.count(f'.com/{n[:-10]}</loc>') != 1: bad.append(f'sitemap.xml: {n}')
import xml.dom.minidom as X; X.parseString(xml)
print('замечаний', len(bad)); print('\n'.join(bad[:40])); sys.exit(bool(bad))
