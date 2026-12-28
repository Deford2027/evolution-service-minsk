#!/usr/bin/env python3
"""Ворота уникальности для страниц моделей /brands/<марка>/<модель>/ боевого репо.

Логика та же, что в scripts/proverka_pered_indeksom.py прототипа (Артём 08.11.2026):
совпадение с ближайшей соседней страницей модели не выше 80 % (шинглы по 5 слов,
марка и модель заменены на X), название модели в связном тексте не чаще 12 раз,
в блоке «Особенности модели» есть факты.
Запуск: python3 -I proto/model-build/vorota.py [slug …]  – без аргументов проверяет все.
Код 1, если хоть одна из названных страниц не прошла.
"""
import html, os, pathlib, re, sys
ROOT = pathlib.Path(os.environ.get('KOREN') or pathlib.Path(__file__).resolve().parents[2])
SH, MAX_SIM, MAX_NAME = 5, 0.80, 12

def visible(t):
    t = re.sub(r'<(script|style|header|footer|nav)\b.*?</\1>', ' ', t, flags=re.S)
    t = re.sub(r'<form\b.*?</form>', ' ', t, flags=re.S)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', t)).split())

def names(t):
    m = re.search(r'<p class="w-crumbs">(.*?)</p>', t, re.S)
    parts = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in (m.group(1).split(' / ') if m else [])]
    out = [p for p in parts[2:] if p]
    h1 = re.search(r'<h1>Ремонт и техническое обслуживание \(ТО\) (.*?) в Минске</h1>', t)
    if h1: out.append(h1.group(1))
    return out

def shingles(text, nm):
    for n in sorted(nm, key=len, reverse=True):
        text = text.replace(n, 'X')
    w = re.findall(r'\w+', text.lower())
    return {' '.join(w[i:i + SH]) for i in range(max(0, len(w) - SH + 1))}

pages = {}
for f in sorted(ROOT.glob('brands/*/*/index.html')):
    t = f.read_text(encoding='utf8')
    nm = names(t)
    osob = re.search(r'data-name="Особенности модели".*?</section>', t, re.S)
    prose = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', ' '.join(re.findall(r'<(?:p|h1|h2|li)\b[^>]*>(.*?)</(?:p|h1|h2|li)>', re.sub(r'<a\b.*?</a>|<table\b.*?</table>', ' ', t[t.find('<main'):t.find('</main>')], flags=re.S), re.S)))).split())
    model = nm[1] if len(nm) > 1 else ''
    pages[f'{f.parts[-3]}/{f.parts[-2]}'] = dict(sh=shingles(visible(t[t.find('<main'):t.find('</main>')]), nm),
        fakty=bool(osob and '<li>' in osob.group(0)), povtor=prose.count(nm[-1]) if nm else 0, model=model)

want = sys.argv[1:] or list(pages)
bad = 0
for k in want:
    p = pages[k]
    sim, kto = max(((len(p['sh'] & q['sh']) / max(1, len(p['sh'] | q['sh'])), o) for o, q in pages.items() if o != k), default=(0, ''))
    why = []
    if sim > MAX_SIM: why.append(f'совпадает с {kto} на {sim:.0%}')
    if p['povtor'] > MAX_NAME: why.append(f'название повторено {p["povtor"]} раз')
    if not p['fakty']: why.append('нет фактов модели')
    bad += bool(why)
    print(f'{"FAIL" if why else "PASS"}  {k:32} совпадение {sim:.0%} ({kto}), название {p["povtor"]} раз' + ('  – ' + '; '.join(why) if why else ''))
print(f'страниц {len(want)}, не прошли {bad}')
sys.exit(1 if bad else 0)
