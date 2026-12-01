#!/usr/bin/env python3
"""Подстановка фото «услуга × марка» на страницы.

Для services/<папка>/<марка>/index.html и модельных подстраниц
services/<папка>/<марка>/<модель>/index.html: если есть
img/hero/<префикс>-<марка>.webp, ставит его в img.hero__img и og:image.
Подстраницы моделей берут фото своей марки. Без аргументов – все услуги;
с аргументами – только перечисленные папки услуг. --check – только
проверка битых путей у всех страниц services/.

  python3 -I proto/hero/apply.py                 # все услуги
  python3 -I proto/hero/apply.py repair brakes   # выбранные
  python3 -I proto/hero/apply.py --check
"""
import glob, os, re, sys

ROOT = os.getcwd()
SITE = "https://evolutioncarservice.com"
PREFIX = {
    "maintenance": "to", "diagnostics": "diagnostika", "russification": "rusifikaciya", "repair": "remont",
    "brakes": "tormoza", "suspension": "podveska", "high-voltage-battery": "batareya", "software-update": "proshivka",
    "apps": "prilozheniya", "air-conditioning": "air-conditioning", "oil-change": "oil-change",
    "body-repair": "body-repair", "master-account": "master-account", "pandora-alarm": "pandora-alarm",
    "parts": "parts", "sim-internet": "sim-internet",
}
IMG = re.compile(r'(<img class="hero__img" src=")([^"]*)(")')
OG = re.compile(r'(<meta property="og:image" content=")([^"]*)(")')


def pages(folders):
    for folder in folders:
        for p in sorted(glob.glob(os.path.join(ROOT, "services", folder, "*", "index.html")) +
                        glob.glob(os.path.join(ROOT, "services", folder, "*", "*", "index.html"))):
            yield folder, p


def check():
    broken = 0
    for p in glob.glob(os.path.join(ROOT, "services", "**", "index.html"), recursive=True):
        m = IMG.search(open(p, encoding="utf-8").read())
        if m and not os.path.isfile(os.path.normpath(os.path.join(os.path.dirname(p), m.group(2)))):
            print(f"BROKEN {os.path.relpath(p, ROOT)} -> {m.group(2)}")
            broken += 1
    print(f"проверка путей: битых {broken}")
    return broken


def main():
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    folders = sys.argv[1:] or list(PREFIX)
    changed = 0
    for folder, p in pages(folders):
        rel = os.path.relpath(p, os.path.join(ROOT, "services", folder)).split(os.sep)
        brand = rel[0]
        name = f"{PREFIX[folder]}-{brand}.webp"
        if not os.path.isfile(os.path.join(ROOT, "img/hero", name)):
            continue                      # своего фото нет – остаётся общее фото услуги
        depth = len(os.path.relpath(os.path.dirname(p), ROOT).split(os.sep))
        src = "../" * depth + "img/hero/" + name
        html = open(p, encoding="utf-8").read()
        new = IMG.sub(lambda m: m.group(1) + src + m.group(3), html, count=1)
        new = OG.sub(lambda m: m.group(1) + f"{SITE}/img/hero/{name}" + m.group(3), new, count=1)
        if new != html:
            open(p, "w", encoding="utf-8").write(new)
            changed += 1
            print(f"OK {os.path.relpath(p, ROOT)} -> {name}")
    print(f"изменено страниц: {changed}")
    check()


if __name__ == "__main__":
    main()
