#!/usr/bin/env python3
"""Сборка статей блога из Markdown по шаблону уже вышедшей статьи.

Статья – proto/blog-build/stati/<slug>.md + <slug>.json (метаданные).
Запуск из корня репо: python3 proto/blog-build/build.py <slug> [<slug> ...]
Пишет blog/<slug>/index.html, добавляет карточки в blog/index.html (в начало списка и в JSON-LD),
строки в sitemap.xml и sitemap/index.html. Повторный запуск обновляет, а не дублирует.

Формат MD: «# H1», первый абзац – лид, «**На заметку:** / **Внимание:** / **Гарантия:**» – плашки,
## и ###, таблицы |..|, списки «- » и «1. », раздел «## Частые вопросы…» с парами «В: вопрос» + ответ –
уходит в блок FAQ (в тело статьи не попадает). Ссылки пишутся от корня сайта: /services/...
Метаданные JSON: title, desc, crumb, tag, img (файл в img/hero), alt, date (ГГГГ-ММ-ДД),
cta: [h2, p], links: [[href, заголовок, подпись] ×3], rel: [slug, slug].
"""
import datetime, hashlib, html, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TPL = REPO / "blog/to-geely-v-minske/index.html"
P = "/evolution-service-minsk"          # префикс Pages; при выкладке на бой заменяется на «/»
SITE = "https://evolutioncarservice.com"
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()


def date_ru(d):
    y, m, dd = map(int, d.split("-"))
    return f"{dd} {MONTHS[m - 1]} {y}"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((/[^)]*)\)", lambda m: f'<a href="{P}{m.group(2)}">{m.group(1)}</a>', t)
    return t


def plain(t):
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t).replace("**", "")


def parse(md):
    lines = md.strip("\n").split("\n")
    h1 = lines[0][2:].strip()
    blocks, faq, toc = [], [], []
    i, n, first_p, in_faq = 1, len(lines), True, False
    while i < n:
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("## "):
            title = ln[3:].strip()
            if title.startswith("Частые вопросы"):
                in_faq = True
                i += 1
                continue
            in_faq = False
            toc.append(title)
            blocks.append(f'<h2 id="r{len(toc)}">{inline(title)}</h2>')
            i += 1
            continue
        if in_faq:
            if ln.startswith("В: "):
                q = ln[3:].strip()
                i += 1
                while i < n and not lines[i].strip():
                    i += 1
                a = lines[i].strip()
                faq.append((q, a))
            i += 1
            continue
        if ln.startswith("### "):
            blocks.append(f"<h3>{inline(ln[4:].strip())}</h3>")
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < n and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            blocks.append(f'<div class="bl-table bl-table--wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        if ln.startswith("- "):
            items = []
            while i < n and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:].strip())}</li>")
                i += 1
            blocks.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"\d+\. ", ln):
            items = []
            while i < n and re.match(r"\d+\. ", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\d+\. ', '', lines[i]).strip())}</li>")
                i += 1
            blocks.append("<ol>" + "".join(items) + "</ol>")
            continue
        para = ln.strip()
        if first_p:
            blocks.append(f'<p class="bl-lead">{inline(para)}</p>')
            first_p = False
        elif re.match(r"\*\*(На заметку|Внимание|Гарантия):\*\*", para):
            blocks.append(f'<p class="bl-note">{inline(para)}</p>')
        else:
            blocks.append(f"<p>{inline(para)}</p>")
        i += 1
    words = len(re.findall(r"\w+", plain(md)))
    return h1, blocks, faq, toc, max(2, round(words / 180))


def rel_card(slug, cards):
    c = cards[slug]
    return (f'<article class="w-card bl-card" data-tag="{c["tag"]}"><a class="bl-card__img" href="{P}/blog/{slug}/" tabindex="-1" aria-hidden="true">'
            f'<img class="w-photo" src="{P}/img/{c["img"]}" alt="{c["alt"]}" loading="lazy"></a><p class="bl-meta"><span class="bl-tag">{c["tag"]}</span>{c["date"]} · {c["min"]} мин</p>'
            f'<h3><a href="{P}/blog/{slug}/">{c["h1"]}</a></h3><p>{c["desc"]}</p></article>')


def read_cards():
    """Карточки всех статей из blog/index.html: tag, img (после /img/), alt, date, min, h1, desc."""
    s = (REPO / "blog/index.html").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'<article class="w-card bl-card" data-tag="([^"]*)">(.*?)</article>', s, re.S):
        a = m.group(2)
        slug = re.search(r'href="%s/blog/([^/"]+)/"' % P, a).group(1)
        meta = re.search(r'<span class="bl-tag">[^<]*</span>([^·<]+) · (\d+) мин', a)
        out[slug] = dict(tag=m.group(1), img=re.search(r'src="%s/img/([^"]+)"' % P, a).group(1),
                         alt=re.search(r'alt="([^"]*)"', a).group(1), date=meta.group(1).strip(), min=meta.group(2),
                         h1=re.search(r"<h2><a [^>]*>(.*?)</a></h2>", a).group(1), desc=re.search(r"</h2><p>(.*?)</p>", a).group(1))
    return out


def build(slug, cards, css_v):
    md = (HERE / "stati" / f"{slug}.md").read_text(encoding="utf-8")
    a = json.loads((HERE / "stati" / f"{slug}.json").read_text(encoding="utf-8"))
    assert "—" not in md + json.dumps(a, ensure_ascii=False), f"{slug}: длинное тире"
    h1, blocks, faq, toc, mins = parse(md)
    assert len(faq) == 6, f"{slug}: FAQ {len(faq)}, нужно 6"
    url = f"{SITE}/blog/{slug}/"
    ip = a["img"] if "/" in a["img"] else "hero/" + a["img"]   # путь от img/
    img_url = f"{SITE}/img/{ip}"
    title, desc, d = a["title"], a["desc"], a["date"]
    e = lambda t: html.escape(t, quote=True)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": title, "description": desc, "datePublished": d, "dateModified": d,
         "image": img_url, "inLanguage": "ru", "mainEntityOfPage": url,
         "author": {"@type": "Organization", "name": "Evolution Car Service"},
         "publisher": {"@type": "Organization", "name": "Evolution Car Service"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Блог", "item": f"{SITE}/blog/"},
            {"@type": "ListItem", "position": 3, "name": a["crumb"]}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in faq]}]}
    seo = {"title": title, "description": desc, "h1": h1, "zapros": "–", "schema": "BlogPosting", "links": []}
    s = TPL.read_text(encoding="utf-8")
    sub = lambda pat, rep: re.subn(pat, lambda m: rep, s, count=1, flags=re.S)

    def put(pat, rep):
        nonlocal s
        s, k = sub(pat, rep)
        assert k == 1, f"{slug}: не нашёл {pat[:60]}"

    put(r"<title>.*?</title>", f"<title>{e(title)}</title>")
    put(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">')
    put(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    put(r'<script type="application/json" id="w-seo">.*?</script>', f'<script type="application/json" id="w-seo">{json.dumps(seo, ensure_ascii=False)}</script>')
    put(r'<script type="application/ld\+json">.*?</script>', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    put(r'blog/blog\.css\?v=\w+', f"blog/blog.css?v={css_v}")
    put(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">')
    put(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">')
    put(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">')
    put(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{img_url}">')
    put(r'<img class="hero__img" src="[^"]*" width="1672" height="941" alt="[^"]*"',
        f'<img class="hero__img" src="{P}/img/{ip}" width="1672" height="941" alt="{e(a["alt"])}"')
    s = re.sub(r'(<p class="w-crumbs">.*?Блог</a> / )[^<]*(</p><h1>).*?(</h1>)',
               lambda m: m.group(1) + html.escape(a["crumb"], quote=False) + m.group(2) + inline(h1) + m.group(3), s, count=1, flags=re.S)
    put(r'<p class="bl-meta bl-meta--hero">.*?</p>',
        f'<p class="bl-meta bl-meta--hero"><span class="bl-tag">{a["tag"]}</span>{date_ru(d)} · {mins} мин чтения</p>')
    toc_html = "".join(f'<li><a href="#r{k + 1}">{inline(t)}</a></li>' for k, t in enumerate(toc))
    s = re.sub(r'(<aside class="bl-toc"><p class="bl-toc__h">Содержание</p><ol>).*?(</ol>)',
               lambda m: m.group(1) + toc_html + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<article class="bl-body">\n).*?(\n  </article></div>)', lambda m: m.group(1) + "\n".join(blocks) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<div class="bl-cta"><div><h2>).*?(</h2><p>).*?(</p>)',
               lambda m: m.group(1) + inline(a["cta"][0]) + m.group(2) + inline(a["cta"][1]) + m.group(3), s, count=1, flags=re.S)
    links = "".join(f'<a class="bl-link" href="{P}{h}"><b>{inline(b)}</b><span>{inline(sp)}</span></a>' for h, b, sp in a["links"])
    s = re.sub(r'(<div class="bl-links">).*?(</div></div>\n</section>)', lambda m: m.group(1) + links + m.group(2), s, count=1, flags=re.S)
    det = [f'<details{" open" if k == 0 else ""}><summary>{inline(q)}</summary><p>{inline(ans)}</p></details>' for k, (q, ans) in enumerate(faq)]
    faq_html = f'<div class="w-faq__cols"><div class="w-faq__col">{"".join(det[:3])}</div><div class="w-faq__col">{"".join(det[3:])}</div></div>'
    s = re.sub(r'<div class="w-faq__cols">.*?</div></div></div>(\n</section>)', lambda m: faq_html + "</div>" + m.group(1), s, count=1, flags=re.S)
    cards[slug] = dict(tag=a["tag"], img=ip, alt=e(a["alt"]), date=date_ru(d), min=str(mins),
                       h1=html.escape(h1, quote=False), desc=e(desc))
    rel = "".join(rel_card(r, cards) for r in a["rel"])
    s = re.sub(r'(<div class="w-grid" style="--cols:2;--cols-m:1">).*?(</div></div>\n</section>)', lambda m: m.group(1) + rel + m.group(2), s, count=1, flags=re.S)
    for must in (title, url, a["img"], h1, faq[5][0]):
        assert must in s or html.escape(must, quote=False) in s, f"{slug}: нет в итоге {must[:40]}"
    out = REPO / "blog" / slug / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding="utf-8")
    print(f"{slug}: блоков {len(blocks)}, разделов {len(toc)}, FAQ {len(faq)}, {mins} мин")
    return dict(slug=slug, title=title, h1=h1, d=d)


def update_index(built, cards):
    p = REPO / "blog/index.html"
    s = p.read_text(encoding="utf-8")
    for b in built:                        # убрать старые карточки этих статей
        s = re.sub(r'<article class="w-card bl-card" data-tag="[^"]*"><a class="bl-card__img" href="%s/blog/%s/".*?</article>' % (P, b["slug"]), "", s, flags=re.S)
    new = "".join(rel_card(b["slug"], cards).replace("<h3>", "<h2>").replace("</h3>", "</h2>") for b in built)
    first = s.find('<article class="w-card bl-card"')
    s = s[:first] + new + s[first:]
    m = re.search(r'"blogPost": (\[.*?\])\}', s, re.S)
    posts = json.loads(m.group(1))
    urls = {f"{SITE}/blog/{b['slug']}/" for b in built}
    posts = [{"@type": "BlogPosting", "headline": b["title"], "url": f"{SITE}/blog/{b['slug']}/", "datePublished": b["d"]} for b in built] + \
            [x for x in posts if x["url"] not in urls]
    s = s[:m.start(1)] + json.dumps(posts, ensure_ascii=False) + s[m.end(1):]
    for tag in {cards[b["slug"]]["tag"] for b in built}:
        if f'<button type="button" data-tag="{tag}">' not in s:
            s = re.sub(r'(<div class="bl-tags"[^>]*>.*?)(</div>)', lambda m: m.group(1) + f'<button type="button" data-tag="{tag}">{tag}</button>' + m.group(2), s, count=1, flags=re.S)
    p.write_text(s, encoding="utf-8")


def update_sitemaps(built):
    p = REPO / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    for b in built:
        loc = f"<loc>{SITE}/blog/{b['slug']}/</loc>"
        s = re.sub(r"\s*<url>%s.*?</url>" % re.escape(loc), "", s)
        s = s.replace(f"<url><loc>{SITE}/blog/</loc>", f"<url>{loc}<lastmod>{b['d']}</lastmod><priority>0.7</priority></url>\n  <url><loc>{SITE}/blog/</loc>", 1) \
            if f"<url><loc>{SITE}/blog/</loc>" in s else s.replace("</urlset>", f"  <url>{loc}<lastmod>{b['d']}</lastmod><priority>0.7</priority></url>\n</urlset>")
    p.write_text(s, encoding="utf-8")
    p = REPO / "sitemap/index.html"
    s = p.read_text(encoding="utf-8")
    anchor = f'<tr><td><a href="{P}/blog/to-geely-v-minske/">'
    for b in built:
        row = f'<tr><td><a href="{P}/blog/{b["slug"]}/">/blog/{b["slug"]}</a></td><td>Статья</td><td>{html.escape(b["title"], quote=False)}</td></tr>'
        s = re.sub(r'<tr><td><a href="%s/blog/%s/">.*?</tr>' % (P, b["slug"]), "", s)
        s = s.replace(anchor, row + anchor, 1)
    p.write_text(s, encoding="utf-8")


def main():
    slugs = sys.argv[1:]
    css_v = hashlib.md5((REPO / "blog/blog.css").read_bytes()).hexdigest()[:8]
    cards = read_cards()
    for sl in slugs:                       # карточки новых статей заранее – чтобы «Читайте также» ссылались друг на друга
        a = json.loads((HERE / "stati" / f"{sl}.json").read_text(encoding="utf-8"))
        h1, _, _, _, mins = parse((HERE / "stati" / f"{sl}.md").read_text(encoding="utf-8"))
        e = lambda t: html.escape(t, quote=True)
        cards[sl] = dict(tag=a["tag"], img=a["img"] if "/" in a["img"] else "hero/" + a["img"], alt=e(a["alt"]), date=date_ru(a["date"]), min=str(mins),
                         h1=html.escape(h1, quote=False), desc=e(a["desc"]))
    built =[build(sl, cards, css_v) for sl in slugs]
    update_index(built, cards)
    update_sitemaps(built)
    print("готово:", len(built))


if __name__ == "__main__":
    main()
