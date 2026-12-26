#!/usr/bin/env python3
"""Блок «Отзывы наших клиентов», вариант А2 (выбор Артёма 26.12.2026): три карточки, в каждой два фото.
   sobrat.py <корень сайта> – репо (адреса с /evolution-service-minsk/) или снимок боя. Повторный запуск безопасен.
Меняет: блок «Текстовые отзывы» везде, где он есть; оценку и ссылку старой карточки Монтажников -> карточка Машерова, 15/4; стиль и его версию.
Новый отзыв: поправить R и OC, фото в proto/otzyvy/img (номера закрыты, логотип на месте), запустить снова. После генерации страниц из старых образцов – тоже."""
import hashlib, pathlib, re, shutil, sys
T = pathlib.Path(__file__).resolve().parent; K = pathlib.Path(sys.argv[1]).resolve()
OC = ('5,0', '61 оценка', '50 отзывов'); OCD = '61 оценке'            # снято с карточки 26.12.2026
Y = 'https://yandex.by/maps/org/evolution_car/132455069371/reviews/'; STAR = 'https://yandex.by/maps/org/evolution_car_service/125002622708/reviews/'
R = [('Павел Мацкевич', '30 октября 2026', 'avvfk52p6v9b0tj4amhnauybuc', 'Про сервис без лишних услуг',
      'Обслуживал машину в Evolution Car, всё прошло отлично: быстро, чётко, без навязывания лишних услуг. Ребята объясняют по-человечески, цены адекватные. Однозначно рекомендую. И машину буду покупать здесь&nbsp;🤝',
      [('otz-matskevich-1', 'Фото из отзыва Павла Мацкевича: машины в сервисе'), ('otz-matskevich-2', 'Фото из отзыва Павла Мацкевича: машины в зале')]),
     ('Павел Б.', '13 июня 2026', 'ug160e87dm8ew2h9jyn54b77mr', 'Про машину, которую привезли на эвакуаторе',
      'Объездил кучу сервисов и уже смирился с тем, что машина будет кирпичом. Привезли на эвакуаторе к ребятам. Специалисты – профессионалы своего дела, оживили. Спасибо, рекомендую.',
      [('otz-zal-1', 'Zeekr у подъёмника в техцентре на Машерова, 15/4'), ('otz-zal-2', 'Машина с открытым капотом у подъёмника в техцентре')]),
     ('Андрей Е.', '20 августа 2026', '97rzcwrqky69fhtz4hk5da6qdc', 'Про Zeekr 001: купил и обслуживает здесь',
      'Покупал Zeekr 001 в данной компании, здесь же и обслуживаю. Все четко как всегда. … Рекомендую! Отзывчивые ребята, делают больше чем ожидаешь!',
      [('otz-andrey-1', 'Фото из отзыва Андрея Е.: машина в сервисе'), ('otz-zal-3', 'Машины в зале техцентра на Машерова, 15/4')])]
CSS = '''
/* otz:nachalo – отзывы А2: два фото в карточке (proto/otzyvy/sobrat.py) */
.otz-r { display: flex; align-items: center; gap: 12px; font-size: 14px; line-height: 1.4; color: var(--muted); text-decoration: none; white-space: nowrap; }
.otz-r b { font-size: 30px; font-weight: 500; letter-spacing: -.6px; color: var(--ink); }
.otz-r u { color: var(--green); text-underline-offset: 3px; }
.otz-st { display: block; flex: none; width: 104px; height: 18px; background: #e0a526; -webkit-mask: var(--otz) 0 0 / 20.8px 18px repeat-x; mask: var(--otz) 0 0 / 20.8px 18px repeat-x; --otz: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 2.5l2.9 6.2 6.6.7-5 4.5 1.4 6.6L12 17.2l-5.9 3.3 1.4-6.6-5-4.5 6.6-.7z'/%3E%3C/svg%3E"); }
.otz .rev { gap: 0; padding: 0; overflow: hidden; }
.otz-ph { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding: 10px 10px 0; }
.otz-ph img { display: block; width: 100%; height: 220px; object-fit: cover; border-radius: 10px; cursor: zoom-in; }
.otz-b { display: flex; flex-direction: column; flex: 1; gap: 16px; padding: 24px 28px 26px; }
.otz .rev h3 { font-size: 21px; letter-spacing: -.3px; margin: 0; }
.otz .rev p { font-size: 16px; line-height: 1.55; margin: 0; }
.otz-k { display: flex; align-items: center; gap: 12px; margin-top: auto; padding-top: 20px; border-top: 1px solid var(--line); font-size: 14px; line-height: 1.4; color: var(--muted); }
.otz-k i { flex: none; display: grid; place-items: center; width: 42px; height: 42px; border-radius: 50%; background: var(--green); color: #fff; font: 500 16px/1 var(--font); }
.otz-k b { display: block; font-weight: 500; font-size: 16px; color: var(--ink); }
.otz-k a { color: inherit; white-space: nowrap; text-decoration: underline; text-underline-offset: 3px; }
@media (min-width: 768px) and (max-width: 1100px) { .otz-ph img { height: 190px; } }
@media (max-width: 767px) { .otz-r { white-space: normal; gap: 10px; margin-top: 12px; } .otz-r b { font-size: 26px; } .otz-ph img { height: 170px; } .otz-b { gap: 14px; padding: 20px 20px 22px; } .otz .rev h3 { font-size: 20px; } }
/* otz:konec */
'''
def blok(pre):
    st = '<span class="otz-st" role="img" aria-label="5 из 5"></span>'; o = []
    for n, d, u, h, t, f in R:
        ph = ''.join(f'<img src="{pre}/img/reviews/{x}.webp" width="{W[x][0]}" height="{W[x][1]}" loading="lazy" alt="{a}" data-zoom>' for x, a in f)
        o.append(f'<article class="rev card"><div class="otz-ph">{ph}</div><div class="otz-b">{st}<h3>{h}</h3><p>«{t}»</p><div class="otz-k"><i aria-hidden="true">{n[0]}</i><div><b>{n}</b>{d} · <a href="{Y}?reviews%5BpublicId%5D={u}&amp;utm_source=review" target="_blank" rel="noopener">Яндекс Карты</a></div></div></div></article>')
    return (f'<div class="head rv"><div><h2 class="h2">Отзывы наших клиентов</h2></div><a class="otz-r" href="{Y}" target="_blank" rel="noopener"><b>{OC[0]}</b>{st}<span>{OC[1]} и {OC[2]}<br><u>на Яндекс Картах</u></span></a></div>'
            f'<div class="revs revs--3 otz lenta rv">{"".join(o)}</div><p class="cnt" aria-hidden="true"><span>1 / {len(R)} · листайте вбок</span><i>{"<b></b>" * len(R)}</i></p></div>')
def razmer(p):                                       # размер webp (VP8) без Pillow: скрипт запускают с python3 -I
    b = p.read_bytes()[:40]; assert b[12:16] == b'VP8 ', p; return int.from_bytes(b[26:28], 'little') & 16383, int.from_bytes(b[28:30], 'little') & 16383
W = {x: razmer(T / 'img' / f'{x}.webp') for r in R for x, _ in r[5]}
(K / 'img/reviews').mkdir(parents=True, exist_ok=True)
for x in W: shutil.copyfile(T / 'img' / f'{x}.webp', K / 'img/reviews' / f'{x}.webp')
s = K / 'style.css'; c = s.read_text(encoding='utf-8'); c = re.sub(r'\n/\* otz:nachalo.*?otz:konec \*/\n', '', c, flags=re.S).rstrip('\n') + '\n' + CSS
s.write_text(c, encoding='utf-8'); v = hashlib.md5(c.encode()).hexdigest()[:8]
nb = no = 0
for f in sorted(K.rglob('*.html')):
    r = f.relative_to(K).as_posix()
    if re.match(r'(proto|varianty|otchety|kartochki|admin)/', r): continue
    a = t = f.read_text(encoding='utf-8'); pre = '/evolution-service-minsk' if '/evolution-service-minsk/' in t else ''
    t, n = re.subn(r'(<section[^>]*data-name="Текстовые отзывы"[^>]*>\s*<div class="(?:w-wrap|wrap)">).*?(\s*</section>)', lambda m: m[1] + blok(pre) + m[2], t, flags=re.S); nb += n
    SP = r'(?:\s|&nbsp;)'; t = re.sub(rf'(?<!\d)164{SP}оценки', OC[1], t); t = re.sub(rf'(?<!\d)164{SP}оценкам', OCD, t); t = re.sub(rf'(?<!\d)63{SP}отзыва', OC[2], t).replace(STAR, Y)
    t = re.sub(r'(style\.css\?v=)[0-9a-f]+', r'\g<1>' + v, t)
    if t != a: f.write_text(t, encoding='utf-8'); no += 1
    assert not re.search(r'125002622708|(?<!\d)(63|164)(\s|&nbsp;)(отзыв|оцен)', t), r
    assert n <= 1, r
print(f'отзывы А2: блоков {nb}, страниц изменено {no}, стиль {v}')
