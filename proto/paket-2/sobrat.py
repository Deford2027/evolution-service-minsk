#!/usr/bin/env python3
"""Пакет 2 (Артём 26.12.2026): свои кадры на страницы «услуга × марка» – машина этой марки в цехе.
Запуск: python3 -I proto/paket-2/sobrat.py <корень>  – репо или снимок боевого. Повторный запуск безопасен.
Файлы – img/hero/<услуга>-<марка>.webp (новые имена: кэш картинок в бою – год)."""
import json, pathlib, re, shutil, sys
R = pathlib.Path(sys.argv[1]).resolve(); SRC = pathlib.Path.home() / 'Downloads/Deford/gemini-hero/services'
IMYA = {'BYD Tang': 'BYD Tang L'}  # на кадре Tang L
d = json.loads((SRC / 'manifest.json').read_text()); d = d if isinstance(d, list) else d.get('items') or list(d.values())
SL = {'TO': 'maintenance', 'diagnostika': 'diagnostics', 'rusifikaciya': 'russification', 'remont': 'repair', 'tormoza': 'brakes', 'podveska': 'suspension',
      'batareya': 'high-voltage-battery', 'proshivka': 'software-update', 'prilozheniya': 'apps'}
n = net = 0
for x in d:
    s, b = SL.get(x['folder'], x['folder']), x['brand']
    src = SRC / x['folder'] / 'final' / x['filename']
    if s == 'body-repair': continue  # скрыт, не возвращать без Артёма
    if not src.is_file(): net += 1; continue
    f = R / 'services' / s / b / 'index.html'; t = f.read_text(encoding='utf-8'); img = f'{s}-{b}.webp'
    (R / 'img/hero').mkdir(parents=True, exist_ok=True); shutil.copyfile(src, R / 'img/hero' / img)
    m = re.search(r'<img class="hero__img" src="\.\./\.\./\.\./img/hero/([a-z0-9-]+\.webp)"([^>]*?) alt="([^"]*)"', t); assert m, f
    alt = f"{IMYA.get(x['model'], x['model'])} в автосервисе, Минск"
    t2 = t.replace(m[0], f'<img class="hero__img" src="../../../img/hero/{img}" width="1672" height="941" alt="{alt}"')
    t2, k = re.subn(r'(<meta property="og:image" content="https://evolutioncarservice\.com/img/hero/)[a-z0-9-]+\.webp', rf'\g<1>{img}', t2); assert k == 1, f
    if t2 != t: f.write_text(t2, encoding='utf-8'); n += 1
print(f'страниц изменено {n}, кадра нет {net}')
