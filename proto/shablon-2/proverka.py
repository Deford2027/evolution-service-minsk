#!/usr/bin/env python3
"""Проверка данных шаблона 2. Запуск: python3 -I proto/shablon-2/proverka.py [ключ …] – без аргументов все.
Код 1 – есть ошибки. Ловит: длинное тире, марки масла, цены, адреса и чужие сервисы в тексте, повторы названия,
мало своих слов, выдуманные услуги, блок «Слабые места» без двух источников, дословные повторы между моделями."""
import json, pathlib, re, sys
from collections import defaultdict
D = pathlib.Path(__file__).resolve().parent
USL = ['Техническое обслуживание (ТО)', 'Диагностика', 'Замена масла', 'Тормоза', 'Ходовая и подвеска', 'Заправка кондиционера', 'Русификация',
       'Установка приложений', 'Высоковольтная батарея', 'Редуктор, электромотор, инвертор', 'Проверка перед покупкой', 'Сигнализация Pandora']
MASLA = r'castrol|shell|mobil\b|ravenol|motul|liqui|idemitsu|total(?:energies)?\b|sk zic|\bzic\b|lopal|petronas|valvoline|\bbot ?\d{3}|e6 idhtf|dhtf-01|v-uplo|gulf|fuchs|лукойл|filtron|\bmann\b|bosch|longlife'
STOP = [('длинное тире', '—'), ('марка масла или фильтра', '(?i)' + MASLA), ('цена', r'(?i)\d[\d  ]*\s?(?:₽|руб|byn|\$|€|долл|юан)'),
        ('адрес сайта', r'(?i)https?:|www\.|\.(?:ru|com|by|cn|net)\b'), ('площадка или чужой сервис', r'(?i)\bdrive2|\bдром\b|avito|форум'),
        ('похвальба опытом', r'(?i)мы часто|к нам часто|чаще всего к нам|из нашей практики|наш опыт'), ('кузовной ремонт', r'(?i)кузовн\w+ ремонт|покраск'),
        ('иероглифы', r'[\u4e00-\u9fff]'), ('бизнес-дилер в Минске', r'(?i)zeekr minsk|официальный дилер')]

def fl(x):
    if isinstance(x, str): return [x]
    return [s for y in (x.values() if isinstance(x, dict) else x) for s in fl(y)]

def check(k, d):
    er = []
    for f in ('brand', 'slug', 'full', 'description', 'hero', 'slabye', 'to', 'diag', 'uslugi', 'versii', 'faq', 'cta', 'istochniki'):
        if not d.get(f): er.append(f'нет поля {f}')
    if er: return er
    if k != f'{d["brand"]}-{d["slug"]}': er.append('имя файла не совпадает с brand-slug')
    txt = fl({x: y for x, y in d.items() if x not in ('istochniki', 'brand', 'slug')})
    for s in txt:
        for n, p in STOP:
            m = re.search(p, s)
            if m: er.append(f'{n}: «{m[0]}» в «{s[:70]}»')
    n = len(re.findall(r'\w+', ' '.join(txt)))
    if not 520 <= n <= 1000: er.append(f'слов {n}, нужно 520–1000')
    c = d['slabye']['cards']
    if not 3 <= len(c) <= 5 or any(len(x) != 3 for x in c): er.append('slabye.cards: 3–5 карточек [признак, причина, что сделаем]')
    if 'слабые места' in d['slabye']['kicker'].lower():
        src = d['istochniki'].get('слабые места', {})
        for x in c:
            vl = re.search(r'владельцев: (\d+)', ' '.join(src.get(x[0], [])))  # одна страница, но на ней 3+ разных владельца
            if vl and int(vl[1]) >= 3 and 'http' in ' '.join(src[x[0]]): continue
            if len(set(re.findall(r'https?://(?:www\.|m\.)?([^/ ]+)', ' '.join(src.get(x[0], []))))) < 2: er.append(f'меньше двух независимых источников: «{x[0]}»')
    if not 5 <= len(d['faq']) <= 7: er.append('faq: 5–7')
    if not 4 <= len(d['to']['rows']) <= 10: er.append('to.rows: 4–10')
    if len(d['uslugi']['cards']) != 4: er.append('uslugi.cards: ровно 4')
    for x in d['uslugi']['cards']:
        if x[0] not in USL: er.append(f'нет такой услуги: {x[0]}')
    if len(d['diag']['li']) not in range(5, 8): er.append('diag.li: 5–7')
    if len(d['hero']['li']) != 3: er.append('hero.li: 3')
    if len(d['description']) not in range(110, 181): er.append(f'description {len(d["description"])} знаков, нужно 110–180')
    for r in (d.get('zhidkosti') or {}).get('rows', []):
        if len(r) != 3 or len(r[1]) > 18 or len(r[2]) > 16: er.append(f'жидкости: [узел, допуск до 18 знаков, объём до 16]: {r}')
    v = d['versii']
    if v.get('rows') and any(len(r) != len(v['head']) for r in v['rows']): er.append('versii: число колонок')
    if len(v.get('head', [])) > 3: er.append('versii: не больше 3 колонок – на телефоне не влезет')
    if len([u for u in fl(d['istochniki']) if u.startswith('http')]) < 3: er.append('меньше 3 ссылок в istochniki')
    return er

A = {f.stem: json.loads(f.read_text(encoding='utf8')) for f in sorted(D.glob('*.json'))}
want = sys.argv[1:] or list(A); bad = 0
seen = defaultdict(set)
for k, d in A.items():
    nm = [d['full'], d['full'].split(' ', 1)[-1]]
    for s in fl([d['hero'], d['slabye']['cards'], d['diag']['li'], d['uslugi']['cards'], d['versii'].get('li', []), d['faq']]):
        for q in re.split(r'(?<=[.!?])\s+', s):
            for x in nm: q = q.replace(x, 'X')
            if len(q.split()) >= 7: seen[q].add(k)
for k in want:
    er = check(k, A[k]) if k in A else ['нет файла']
    dub = [(q, v - {k}) for q, v in seen.items() if k in v and len(v) > 1]
    if len(dub) > 4: er.append(f'{len(dub)} фраз дословно как у других: ' + '; '.join(f'«{q[:60]}…» = {sorted(v)[0]}' for q, v in dub[:4]))
    bad += bool(er); print('FAIL' if er else 'PASS', k, *('\n   – ' + x for x in er))
print(f'проверено {len(want)}, с ошибками {bad}'); sys.exit(bool(bad))
