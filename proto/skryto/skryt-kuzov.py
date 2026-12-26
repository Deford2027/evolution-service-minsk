#!/usr/bin/env python3
"""Скрыть услугу «Кузовной ремонт» (Артём 26.12.2026): меню, подвал, хаб услуг, карта сайта, статьи, sitemap.
Запуск: skryt-kuzov.py <корень сайта>  – корень репо или снимок боевого. Повторный запуск ничего не меняет.
Сами страницы лежат в proto/skryto/body-repair, адреса закрыты 301 в .htaccess.
Запчасти «кузовные детали под заказ» НЕ трогаем – это услуга «Запчасти»."""
import re,sys,pathlib
root=pathlib.Path(sys.argv[1]); SKIP={'proto','varianty','otchety','kartochki','.git','.genimg','admin'}
P=r'(?:/evolution-service-minsk)?/services/body-repair/'
def html(s):
    s=re.sub(r'<a class="mg-row" href="'+P+r'"[^>]*>.*?</a>','',s,flags=re.S)
    s=re.sub(r'<div class="mg-pane" id="s-body-repair".*?</div><div class="mg-act">.*?</div></div>','',s,flags=re.S)
    s=re.sub(r'<article class="w-card"><h3><a href="'+P+r'">.*?</article>','',s,flags=re.S)
    s=re.sub(r'<tr><td><a href="'+P+r'[^"]*">(?:(?!</tr>).)*</tr>','',s,flags=re.S)
    s=re.sub(r'<a class="bl-link" href="'+P+r'[^"]*">.*?</a>','',s,flags=re.S)
    s=re.sub(r'<li><a href="'+P+r'[^"]*">(?:(?!</li>).)*</li>','',s,flags=re.S)
    s=re.sub(r'<li><b>(?:Кузовной ремонт|Ремонт кузова|Покраска кузовных деталей)(?:(?!</li>).)*</li>','',s,flags=re.S)
    s=re.sub(r'<a href="'+P+r'">Кузовной ремонт</a>','',s)
    s=re.sub(r'"/services/body-repair(?:/\w+)?",|,"/services/body-repair(?:/\w+)?"','',s)
    s=s.replace(' – после удара или для кузовного ремонта.',' – для замены после удара.')
    s=s.replace('Услуги <small>16</small>','Услуги <small>15</small>')
    s=s.replace('img/hero/body-repair.webp','img/hero/batareya.webp').replace('alt="Кузовной ремонт электромобиля в техцентре"','alt="Проверка высоковольтной батареи электромобиля в техцентре"')
    return s
n=0
for p in root.rglob('*'):
    rel=p.relative_to(root)
    if rel.parts[0] in SKIP or not p.is_file() or 'body-repair' in rel.parts: continue
    if p.suffix not in('.html','.xml'): continue
    s=p.read_text(encoding='utf-8')
    t=html(s) if p.suffix=='.html' else re.sub(r'[ \t]*<url><loc>[^<]*/services/body-repair/(?:(?!</url>).)*</url>\n?','',s,flags=re.S)
    if t!=s: p.write_text(t,encoding='utf-8'); n+=1; print(rel)
print('изменено',n,file=sys.stderr)
