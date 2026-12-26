#!/usr/bin/env python3
"""Подбор образцов: для каждой модели из cars.json находит реальное фото на
Wikimedia Commons (свободные лицензии), Codex выбирает лучший кадр, скрипт
скачивает его в .genimg/refs/<brand>-<slug>.jpg и пишет ref в cars.json.

Запуск из корня репо:
  python3 -I proto/hero/refs.py            # все модели без ref
  python3 -I proto/hero/refs.py lixiang-l6 # конкретные
  python3 -I proto/hero/refs.py --sheet    # только сетка выбранных образцов
"""
import json, os, re, shutil, subprocess, sys, urllib.parse

ROOT = os.getcwd()
CARS = os.path.join(ROOT, "proto/hero/cars.json")
WORK = os.path.join(ROOT, ".genimg/refs")
UA = {"User-Agent": "hero-ref-bot/1.0"}
API = "https://commons.wikimedia.org/w/api.php"
BAD = re.compile(r"interior|rear|heck|engine|dashboard|cockpit|seat|wheel|rim|badge|logo|emblem|trunk|charging|screen|steering|console|light\b|lamp|detail|grille", re.I)
MAX_CAND = 8


def log(msg):
    print(msg, flush=True)
    with open(os.path.join(WORK, "refs.log"), "a") as f:
        f.write(msg + "\n")


def curl(url, path=None):
    # curl, а не urllib: у python.org-сборки на маке нет корневых сертификатов
    cmd = ["curl", "-sfL", "--max-time", "60", "-A", UA["User-Agent"], url]
    if path:
        subprocess.run(cmd + ["-o", path], check=True)
        return None
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def get_json(params):
    return json.loads(curl(API + "?" + urllib.parse.urlencode(params)))


def download(url, path):
    curl(url, path)


def candidates(queries):
    seen, out = set(), []
    for q in queries:
        # «Category:…» – файлы категории: работает, когда поиск Commons перегружен
        gde = ({"generator": "categorymembers", "gcmtitle": q, "gcmtype": "file", "gcmlimit": 50} if q.startswith("Category:")
               else {"generator": "search", "gsrnamespace": 6, "gsrsearch": q, "gsrlimit": 30})
        d = get_json({"action": "query", "format": "json", **gde, "prop": "imageinfo",
                      "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1600})
        if "error" in d:   # отказ сервиса – не «фото нет»
            raise RuntimeError(d["error"].get("code"))
        pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        for p in pages:
            t = p["title"]
            ii = p["imageinfo"][0]
            if t in seen or ii.get("mime") not in ("image/jpeg", "image/png"):
                continue
            if ii["width"] < 1200 or ii["width"] < ii["height"] or BAD.search(t):
                continue
            meta = ii.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            seen.add(t)
            out.append({"file": t, "license": lic, "page": ii.get("descriptionurl", ""),
                        "thumb": ii.get("thumburl") or ii["url"]})
            if len(out) >= MAX_CAND:
                return out
    return out


def pick(model, cands, cdir):
    imgs = []
    for i, c in enumerate(cands, 1):
        p = os.path.join(cdir, f"c{i}.jpg")
        if not os.path.exists(p):
            download(c["thumb"], p)
        imgs.append(p)
    out = os.path.join(cdir, "pick.txt")
    prompt = (
        f"Тебе приложены {len(imgs)} фото, по порядку c1…c{len(imgs)}. Нужен один образец автомобиля {model['name']} "
        "для генерации картинки. Выбери лучший кадр по правилам: на фото именно эта модель (не другая модель марки, "
        "не концепт, не предыдущее поколение, если видно, что это оно); снаружи, вид спереди-сбоку (три четверти), "
        "машина целиком в кадре, не обрезана, не закрыта людьми и другими машинами, хороший свет, резко. "
        "Если ни одно фото не показывает эту модель снаружи целиком – ответь 0. "
        'Ответь ОДНОЙ строкой JSON без пояснений: {"pick": <номер или 0>, "confident": true|false, "why": "<коротко>"}'
    )
    cmd = ["codex", "exec", "-m", "gpt-5.6-luna", "-c", "model_reasoning_effort=low", "-s", "read-only",
           "--skip-git-repo-check", "-C", cdir, "-o", out]
    for p in imgs:
        cmd += ["-i", p]
    cmd += ["--", prompt]  # -i жадный: без -- промт уйдёт в список картинок
    subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    txt = open(out).read() if os.path.exists(out) else ""
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0)) if m else {"pick": 0, "confident": False, "why": "нет ответа Codex"}


def sheet(data):
    items = [m for m in data["models"] if m.get("ref")]
    if len(items) < 2:  # xstack не принимает один вход
        return
    args, filt, ins, lay = [], "", "", []
    cols = 5
    for k, m in enumerate(items):
        args += ["-i", os.path.join(WORK, f"{m['brand']}-{m['slug']}.jpg")]
        label = f"{m['brand']}-{m['slug']}".replace(":", "")
        filt += (f"[{k}:v]scale=384:216:force_original_aspect_ratio=decrease,pad=384:216:(ow-iw)/2:(oh-ih)/2,"
                 f"drawtext=text='{label}':fontcolor=yellow:fontsize=18:box=1:boxcolor=black@0.7:x=4:y=4[v{k}];")
        ins += f"[v{k}]"
        lay.append(f"{(k % cols) * 384}_{(k // cols) * 216}")
    out = os.path.join(WORK, "refs-sheet.jpg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args, "-filter_complex",
                    f"{filt}{ins}xstack=inputs={len(items)}:layout={'|'.join(lay)}:fill=white",
                    "-frames:v", "1", "-q:v", "4", out], check=True, stderr=subprocess.DEVNULL)
    log(f"Сетка образцов: {out}")


def main():
    os.makedirs(WORK, exist_ok=True)
    data = json.load(open(CARS))
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--sheet" not in sys.argv:
        for m in data["models"]:
            key = f"{m['brand']}-{m['slug']}"
            if (args and key not in args) or (not args and m.get("ref")):
                continue
            cdir = os.path.join(WORK, "cand", key)
            shutil.rmtree(cdir, ignore_errors=True)   # старые c1…cN и pick.txt не должны смешаться с новыми
            os.makedirs(cdir)
            try:
                cands = candidates(m["queries"])
                if not cands:
                    log(f"NOREF {key}: на Commons нет подходящих фото")
                    continue
                res = pick(m, cands, cdir)
                n = int(res.get("pick", 0))
                if not 1 <= n <= len(cands):
                    log(f"NOREF {key}: Codex не выбрал ({res.get('why')})")
                    continue
                c = cands[n - 1]
                download(c["thumb"], os.path.join(WORK, f"{key}.jpg"))
                m["ref"] = {"file": c["file"], "license": c["license"], "page": c["page"], "url": c["thumb"],
                            "confident": bool(res.get("confident")), "why": res.get("why", "")}
                with open(CARS + ".tmp", "w") as f:   # атомарно: gen.py не прочтёт недописанный файл
                    json.dump(data, f, ensure_ascii=False, indent=1)
                os.replace(CARS + ".tmp", CARS)
                log(f"OK {key}: {c['file']} ({c['license']}) – {res.get('why', '')}")
            except Exception as e:  # сеть, Codex – модель пропускаем, остальные идут
                log(f"FAIL {key}: {e}")
    sheet(data)


if __name__ == "__main__":
    main()
