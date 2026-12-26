#!/usr/bin/env python3
"""Пакет 1 (Артём 26.12.2026 «Делай все»): новые баннеры на 33 старые страницы моделей и снятие осенней акции.
Запуск: python3 -I proto/paket-1/sobrat.py <корень>  – репо или снимок боевого. Повторный запуск безопасен.
Кэш картинок в бою – год, поэтому у заменённых баннеров адрес с версией ?v=<хэш файла>."""
import hashlib, json, pathlib, re, shutil, sys
TUT = pathlib.Path(__file__).resolve().parent; R = pathlib.Path(sys.argv[1]).resolve()
SRC = pathlib.Path.home() / 'Downloads/Deford/gemini-hero'
SKIP = {'proto', 'varianty', 'otchety', 'kartochki', '.git', '.genimg', 'admin'}
B = json.loads((TUT / 'bannery.json').read_text()); V = {}
for k, p in B.items():
    c = [x for x in (SRC / (p + '_Сервис_EV_BY.webp'), SRC / (p + '.webp')) if x.is_file()]
    c = c or sorted((SRC / p).parent.glob(pathlib.Path(p).name + '_Сервис*.webp'))
    assert len(c) == 1, f'баннер {k}: {c}'
    assert (R / 'brands' / re.sub(r'^([a-z]+)-(.*)$', r'\1/\2', k) / 'index.html').is_file(), f'нет страницы {k}'
    (R / 'img/hero').mkdir(parents=True, exist_ok=True); shutil.copyfile(c[0], R / f'img/hero/model-{k}.webp')
    V[f'model-{k}.webp'] = hashlib.md5(c[0].read_bytes()).hexdigest()[:8]
PLASHKA = ('<section class="w-block w-cta-strip" data-n="3а" data-name="Плашка диагностики" data-question="С чего начать, если не знаю, что нужно машине?" data-proof="блок диагностики ниже">\n'
           '  <div class="w-wrap"><div class="w-cta"><p>Не\xa0знаете, что\xa0нужно машине? Начните с\xa0диагностики\xa0– причину и\xa0цену назовём до\xa0начала работ.</p>'
           '<a class="btn btn--green w-btn" href="#zapis">Записаться на\xa0диагностику</a></div></div>\n</section>')
def ban(m):
    return f'{m[1]}?v={V[m[1]]}'
n = a = 0
for f in R.rglob('*.html'):
    if f.relative_to(R).parts[0] in SKIP: continue
    s = t = f.read_text(encoding='utf-8')
    t = re.sub(r'(model-[a-z0-9-]+\.webp)(?:\?v=\w+)?', lambda m: ban(m) if m[1] in V else m[0], t)
    t = re.sub(r'(<img[^>]*?/model-[a-z0-9-]+\.webp\?v=\w+")( width=")1920(" height=")1080"', r'\g<1>\g<2>1672\g<3>941"', t)
    b = t
    t = re.sub(r'<section class="w-block w-cta-strip"[^>]*data-name="Плашка акции".*?</section>', PLASHKA, t, flags=re.S)
    t = re.sub(r'<section class="sec"[^>]*data-name="Плашка акции">.*?</section>\n?', '', t, flags=re.S)
    t = re.sub(r'<details><summary>Есть ли сейчас скидки\?</summary><p>Осенняя акция[^<]*</p></details>', '', t)
    t = re.sub(r', \{"@type": "Question", "name": "Есть ли сейчас скидки\?", "acceptedAnswer": \{"@type": "Answer", "text": "Осенняя акция[^"]*"\}\}', '', t)
    a += b != t
    assert 'Осенняя акция' not in t, f'осталась акция: {f}'
    if t != s: f.write_text(t, encoding='utf-8'); n += 1
# широкие машины: текст первого экрана ложится на решётку – слева темнее, только на компьютере
TEN = '<style id="w-ten">@media (min-width:768px){.hero--in::after{background:linear-gradient(90deg,rgba(0,0,0,.88) 0%,rgba(0,0,0,.74) 38%,rgba(0,0,0,.12) 72%)}}</style>\n'
for k in ('zeekr/9x', 'deepal/s09', 'byd/tang-l', 'voyah/taishan', 'faw/bestune-xiaoma'):
    f = R / 'brands' / k / 'index.html'; t = f.read_text(encoding='utf-8')
    if 'id="w-ten"' not in t: f.write_text(t.replace('</head>', TEN + '</head>', 1), encoding='utf-8'); n += 1
print(f'баннеров {len(V)}, страниц изменено {n}, акция снята на {a}')
