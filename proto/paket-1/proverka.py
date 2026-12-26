#!/usr/bin/env python3
"""Проверка собранного корня против снимка боя: proverka.py <собрано> <снимок> [папка с картинками и остальными файлами боя – список img]
Ссылки внутри сайта ведут на существующие страницы, картинки есть, один H1, JSON-LD читается, нет noindex, префикса Pages, акции, кузовного."""
import json, pathlib, re, sys
N, B = (pathlib.Path(x).resolve() for x in sys.argv[1:3]); IMG = set(pathlib.Path(sys.argv[3]).read_text().split())
bad = []; izm = 0; tit = {}
for f in N.rglob('*.html'):
    r = f.relative_to(N); t = f.read_text(encoding='utf-8'); old = B / r
    m = re.search(r'<title>(.*?)</title>', t, re.S)
    if m: tit.setdefault(m[1], []).append(str(r))
    if old.exists() and old.read_text(encoding='utf-8') == t: continue
    izm += 1; e = lambda x: bad.append(f'{r}: {x}')
    if len(re.findall(r'<h1[ >]', t)) != 1: e('H1 не один')
    if '/evolution-service-minsk/' in t: e('префикс Pages')
    if re.search(r'content="noindex', t) and r.name != '404.html': e('noindex')
    if 'Осенняя акция' in t: e('осенняя акция')
    if 'body-repair' in t: e('кузовной')
    dl = lambda q: re.sub(r'<script.*?</script>', '', q, flags=re.S).count('—')
    if dl(t) > (dl(old.read_text(encoding='utf-8')) if old.exists() else 0): e('длинное тире')      # в юридических текстах оно было до нас
    if '\x00' in t or 'undefined' in t.split('<main')[-1].split('</main>')[0]: e('мусор')
    for j in re.findall(r'<script type="application/(?:ld\+)?json"[^>]*>(.*?)</script>', t, re.S):
        try: json.loads(j)
        except ValueError as x: e(f'JSON {x}')
    if t.count('<section') != t.count('</section>'): e('секции не закрыты')
    for h in set(re.findall(r'href="(/[^"#?]*)', t)):
        p = N / h.strip('/')
        if not (p.is_file() or (p / 'index.html').is_file() or h.strip('/') in IMG): e(f'битая ссылка {h}')
    for h in set(re.findall(r'<img[^>]*?src="([^"?]+)', t)):
        if h.startswith(('http', 'data:')): continue
        p = (N / h.lstrip('/')) if h.startswith('/') else (f.parent / h).resolve()
        if not p.is_file() and str(p.relative_to(N)) not in IMG: e(f'нет картинки {h}')
sm = set(re.findall(r'<loc>https://evolutioncarservice.com/(.*?)</loc>', (N / 'sitemap.xml').read_text()))
nov = {str(f.parent.relative_to(N)) + '/' for f in N.rglob('index.html') if not (B / f.relative_to(N)).exists()}
bad += [f'нет в sitemap: {x}' for x in nov - sm] + [f'в sitemap нет страницы: {x}' for x in sm if not (N / x / 'index.html').is_file()]
bad += [f'повтор title: {v}' for k, v in tit.items() if len(v) > 1 and any(x[:-10] in nov for x in v)]
print(f'изменено и новых страниц {izm}, новых {len(nov)}, sitemap {len(sm)}, ошибок {len(bad)}'); print('\n'.join(bad[:40])); sys.exit(bool(bad))
