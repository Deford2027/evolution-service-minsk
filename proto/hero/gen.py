#!/usr/bin/env python3
"""Фото первых экранов от настоящих машин.

Каждая цель генерируется Codex imagegen с реальным фото модели на входе
(образец из cars.json, файл .genimg/refs/<brand>-<slug>.jpg). Результат
проверяет отдельный вызов Codex-судьи: та же ли модель, на месте ли логотип,
нет ли текста, пуст ли левый край, целы ли руки, европеец ли мастер. Провал –
новая попытка, не больше 3; после трёх – FAIL в журнал, файл на сайте не
меняется.

Запуск из корня репо (по одной картинке, без параллели):
  python3 -I proto/hero/gen.py model-lixiang-l6 brand-lixiang to-zeekr
  python3 -I proto/hero/gen.py --judge <цель> <картинка>   # только проверка
Цели: brand-<марка>, model-<марка>-<модель>, <услуга>-<марка>.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time

ROOT = os.getcwd()
CARS = json.load(open(os.path.join(ROOT, "proto/hero/cars.json")))
REFS = os.path.join(ROOT, ".genimg/refs")
WORK = os.path.join(ROOT, ".genimg/gen")
OUT = os.path.join(ROOT, "img/hero")
TRIES = 3
PASS_SCORE = 8
W, H = 1672, 941

SCENE = (
    "Photorealistic cinematic interior photograph of a modern industrial loft car service centre. Exposed dark red "
    "brick walls, black steel columns and black roof trusses, polished grey concrete floor, blue and black tool "
    "trolleys, shelves with parts softly blurred in the background, two more cars on blue two-post lifts far in the "
    "background, moody dark atmosphere with warm practical lights and cool daylight from high windows, shallow depth "
    "of field, 35mm lens look, high dynamic range, ultra detailed."
)
CAR = (
    "The car is the exact car from the attached reference photo. Reproduce this specific car model faithfully: "
    "identical body shape and proportions, roofline, headlights and daytime running lights, front bumper and grille, "
    "wheel design, mirrors and window line, same paint colour. Do not redesign, restyle or simplify the car. Only the "
    "surroundings, lighting and camera position change."
)
COMPOSITION = (
    "Composition: the LEFT third of the frame is deliberately empty, darker and uncluttered, showing only the shop "
    "floor and distant blurred background, so that text can be overlaid there. The car{who} clearly on the right side "
    "of the frame. The whole car fits inside the frame with some space around it, it is not cropped by the frame edges "
    "and does not reach into the left third."
)
CLEAN = (
    # логотип марки на машине остаётся ВСЕГДА (Артём 25–26.12.2026); закрываем только номер
    "KEEP the native brand emblem of the car and the wheel centre caps exactly as in the reference photo: same shape, "
    "same place, same size, crisp and undistorted. The license plate "
    "area is blank with no characters. No other text, lettering, numbers or signage anywhere "
    "in the image. {hands}No watermark."
)
MECHANIC = (
    "The mechanic is a white European man of Eastern European appearance with fair skin, clearly not of Asian "
    "descent, {look}, wearing a plain black work shirt, black trousers and black nitrile gloves."
)
LOOKS = [
    "about 30 years old with short dark hair and light stubble", "about 45 years old with a short grey beard",
    "about 25 years old, clean-shaven, with light brown hair", "about 38 years old with a neat dark beard",
    "about 50 years old with short greying hair, clean-shaven", "about 33 years old with fair hair and a short beard",
]

# папка услуги → (префикс файла, варианты действия; машина должна оставаться узнаваемой)
SERVICES = {
    "maintenance": ("to", ["the car stands with its bonnet open; the mechanic checks the fluid levels under the bonnet",
                           "the mechanic holds a tablet and inspects the car by a checklist, walking around the front",
                           "the mechanic tightens the wheel bolts on the front wheel with a torque wrench"]),
    "diagnostics": ("diagnostika", ["a laptop on a stand beside the car is connected by a cable to the car; the mechanic studies a graph on the laptop screen",
                                    "the mechanic sits in the open driver's door holding a diagnostic scanner connected by cable",
                                    "the mechanic holds a tablet with diagnostic graphs next to the open bonnet"]),
    "russification": ("rusifikaciya", ["the mechanic sits in the open driver's door working on the central multimedia screen with a laptop on his knees",
                                       "the mechanic leans into the open front door, tapping the large central touchscreen"]),
    "repair": ("remont", ["the bonnet is open; the mechanic works in the engine bay with a wrench",
                          "a removed suspension unit lies on a workbench next to the car; the mechanic inspects it"]),
    "brakes": ("tormoza", ["the front wheel is removed; the mechanic holds new brake pads next to the exposed brake disc and caliper",
                           "the car is slightly raised, front wheel off; the mechanic inspects the brake disc and caliper"]),
    "suspension": ("podveska", ["the car is raised on a two-post lift; the mechanic stands under the front, checking the suspension arms with a pry bar",
                                "the car is raised on a lift; the mechanic inspects a shock absorber and control arm from below"]),
    "high-voltage-battery": ("batareya", ["the car is raised on a lift with the underbody cover removed; the mechanic in orange dielectric gloves measures the high-voltage battery pack with a multimeter",
                                          "the car is raised on a lift; the mechanic in orange insulated gloves inspects the battery pack under the floor"]),
    "software-update": ("proshivka", ["a laptop rests on a protective cover on the front wing, connected by cable; the central screen inside shows a progress bar",
                                      "the mechanic sits in the open driver's door with a laptop connected to the car, the central screen shows a progress bar"]),
    "apps": ("prilozheniya", ["the mechanic sits in the open driver's door holding a smartphone, the central screen shows a grid of app icons without readable text",
                              "the mechanic leans into the open door with a tablet, the central touchscreen shows app icons"]),
    "air-conditioning": ("air-conditioning", ["an air-conditioning recharge station with hoses stands next to the car and is connected under the open bonnet; the mechanic checks its gauges"]),
    "oil-change": ("oil-change", ["the car is raised on a lift; an oil drain container stands under it; the mechanic drains fluid from the reduction gearbox, a new canister on a trolley",
                                  "the car is raised on a lift; the mechanic fills fresh oil into the gearbox from below, an oil drain container nearby"]),
    "body-repair": ("body-repair", ["the mechanic polishes the front wing of the car with a rotary polisher",
                                    "a front bumper has been removed and stands on a stand next to the car; the mechanic sands it"]),
    "master-account": ("master-account", ["the mechanic stands at the open driver's door with a smartphone and a laptop, the central screen shows a profile menu without readable text"]),
    "pandora-alarm": ("pandora-alarm", ["the lower dashboard trim is removed, a wiring harness is visible; the mechanic in the open driver's door holds a small key fob"]),
    "parts": ("parts", ["the mechanic stands next to the car with an original spare part in its box, checking it against a paper invoice; boxes of parts on a shelf nearby"]),
    "sim-internet": ("sim-internet", ["the mechanic sits in the open driver's door inserting a SIM card into the car's SIM tray, the central screen shows network signal icons"]),
}
PREFIX = {v[0]: k for k, v in SERVICES.items()}
BRANDS = sorted({m["brand"] for m in CARS["models"]})


def models_of(brand):
    return [m for m in CARS["models"] if m["brand"] == brand and m.get("ref")]


def resolve(target):
    """цель → (модель из реестра, сцена, есть ли мастер)"""
    if target.startswith("brand-"):
        b = target[6:]
        ms = models_of(b)
        if not ms:
            raise ValueError(f"у марки {b} нет ни одного образца")
        want = CARS["brand_default"].get(b)
        m = next((x for x in ms if x["slug"] == want), None)
        if m is None:
            m = ms[0]
            log(f"NOTE {target}: у модели по умолчанию {want} нет образца, беру {m['slug']}")
        return m, "Main subject placed on the RIGHT half of the frame: a car standing on the shop floor in a front three-quarter view, clean and freshly washed. No people.", False
    if target.startswith("model-"):
        rest = target[6:]
        for m in CARS["models"]:
            if f"{m['brand']}-{m['slug']}" == rest:
                if not m.get("ref"):
                    raise ValueError(f"у модели {rest} нет образца")
                return m, "Main subject placed on the RIGHT half of the frame: a car standing on the shop floor in a front three-quarter view, clean and freshly washed. No people.", False
        raise ValueError(f"нет модели {rest} в cars.json")
    pre, _, b = target.rpartition("-")
    if pre not in PREFIX or b not in BRANDS:
        raise ValueError(f"не понял цель {target}")
    svc = PREFIX[pre]
    si = list(SERVICES).index(svc)
    bi = BRANDS.index(b)
    ms = models_of(b)
    if not ms:
        raise ValueError(f"у марки {b} нет ни одного образца")
    m = ms[(si + bi) % len(ms)]            # разные услуги марки – разные модели
    acts = SERVICES[svc][1]
    act = acts[bi % len(acts)]
    look = LOOKS[(si * 7 + bi) % len(LOOKS)]
    scene = (f"Main subject placed on the RIGHT half of the frame: a car in the workshop and a mechanic. {act[0].upper() + act[1:]}. "
             "The car stays clearly recognisable, its front three-quarter view visible. " + MECHANIC.format(look=look))
    return m, scene, True


def build_prompt(target):
    m, scene, mech = resolve(target)
    hands = "Hands must be anatomically correct with exactly five fingers, no deformed or extra fingers. " if mech else ""
    parts = [SCENE, scene, CAR, COMPOSITION.format(who=" and the mechanic are" if mech else " is"), CLEAN.format(hands=hands)]
    return m, "\n\n".join(parts), mech


def codex(args, prompt, cwd, out, timeout=900, model="gpt-5.6-luna", effort="low"):
    cmd = ["codex", "exec", "-m", model, "-c", f"model_reasoning_effort={effort}", "--skip-git-repo-check",
           "-C", cwd, "-o", out, *args, "--", prompt]   # -- обязателен: -i жадный
    with open(os.path.join(cwd, "codex.out"), "a") as f:
        subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=f, timeout=timeout)


def generate(ref, prompt, dst, cwd):
    instr = ("Сгенерируй одно изображение встроенным imagegen, пропорции 16:9. Приложенное фото – референс машины: "
             "передай его в imagegen как входное изображение. Текст между маркерами передай в imagegen дословно, "
             "символ в символ, не перефразируй и не дополняй.\n\n=== НАЧАЛО ПРОМТА ===\n" + prompt +
             f"\n=== КОНЕЦ ПРОМТА ===\n\nСохрани результат как {dst}. API-ключи и scripts/image_gen.py не используй.")
    codex(["-s", "workspace-write", "-i", ref], instr, cwd, dst + ".log")
    return os.path.exists(dst) and os.path.getsize(dst) > 100_000   # пустой файл – не кадр


def judge(ref, img, model_name, mech, cwd):
    out = img + ".judge.txt"
    q = (f"Первое приложенное фото – реальный автомобиль {model_name} (образец). Второе – сгенерированная картинка для "
         "сайта автосервиса. Ты придирчивый эксперт по автомобилям. Владелец этой модели должен сразу узнать свою "
         "машину; машина «в целом похожего класса» – это провал. Номер на картинке намеренно пустой, это не "
         "отличие. Цвет и ракурс могут отличаться.\n"
         "Сравни по деталям, по каждой ответь true (совпадает с образцом) или false (другая форма/рисунок/положение):\n"
         " silhouette – силуэт и пропорции кузова, высота, длина капота, наклон крыши и задней стойки;\n"
         " headlights – форма фар и рисунок ходовых огней;\n"
         " bumper – форма переднего бампера, воздухозаборники, решётка или её отсутствие;\n"
         " windows – линия окон, стойки, форма боковины;\n"
         " wheels – рисунок дисков;\n"
         " mirrors_handles – зеркала и ручки дверей.\n"
         "same_model – целое 0–10: 10 – все детали совпадают; не больше 6, если не совпадает силуэт или фары; "
         "не больше 7, если не совпадают две любые детали.\n"
         "logo_ok: родной логотип марки стоит на своём месте, как на образце, форма узнаваема и не искажена (true/false).\n"
         "text: есть ли читаемый текст, буквы, цифры, вывески или символы на номере, НЕ считая родного логотипа и названия марки на кузове (true/false).\n"
         "left_empty: в левой трети кадра нет главной машины и людей (размытый дальний фон допустим) (true/false).\n"
         "hands_ok: руки людей анатомически верные; если людей нет – true.\n"
         "mechanic_european: если есть мастер – европейская (славянская) внешность, светлая кожа; если мастера нет – null.\n"
         'Ответь ОДНОЙ строкой JSON: {"silhouette": b, "headlights": b, "bumper": b, "windows": b, "wheels": b, '
         '"mirrors_handles": b, "same_model": n, "logo_ok": b, "text": b, "left_empty": b, "hands_ok": b, '
         '"mechanic_european": b|null, "notes": "<что не совпало, коротко>"}')
    codex(["-s", "read-only", "-i", ref, "-i", img], q, cwd, out, timeout=600, model="gpt-5.6-sol", effort="medium")
    txt = open(out).read() if os.path.exists(out) else ""
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        return None, "судья не ответил"
    try:
        v = json.loads(m.group(0))
        score = int(v.get("same_model") or 0)
    except (ValueError, TypeError):
        return None, "битый ответ судьи"
    bad = []
    if score < PASS_SCORE:
        bad.append(f"модель {v.get('same_model')}/10")
    miss = [k for k in ("silhouette", "headlights", "bumper", "windows", "wheels", "mirrors_handles") if v.get(k) is not True]
    if any(k in miss for k in ("silhouette", "headlights")) or len(miss) > 1:
        bad.append("не совпало: " + ", ".join(miss))
    if v.get("logo_ok") is not True:      # логотип марки на машине – всегда (Артём 25.12.2026)
        bad.append("логотип")
    if v.get("text"):
        bad.append("текст")
    if not v.get("left_empty"):
        bad.append("левый край занят")
    if not v.get("hands_ok"):
        bad.append("руки")
    if mech and v.get("mechanic_european") is not True:
        bad.append("мастер не европеец")
    return v, "; ".join(bad)


def to_webp(png, webp):
    info = subprocess.run(["ffmpeg", "-hide_banner", "-i", png], capture_output=True, text=True).stderr  # ffprobe на маке нет
    m = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", info)
    w = int(m.group(1)) if m else 0
    tmp = webp + ".tmp.webp"   # сначала во временный файл, потом подмена: сбой не портит файл сайта
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", png, "-vf",
                    f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                    "-c:v", "libwebp", "-quality", "85", tmp], check=True)
    os.replace(tmp, webp)
    return w, os.path.getsize(webp) // 1024


def log(line):
    stamp = time.strftime("%d.%m %H:%M")
    print(f"{stamp} {line}", flush=True)
    with open(os.path.join(WORK, "run.log"), "a") as f:
        f.write(f"{stamp} {line}\n")


def run(target):
    m, prompt, mech = build_prompt(target)
    ref = os.path.join(REFS, f"{m['brand']}-{m['slug']}.jpg")
    cwd = os.path.join(WORK, target)
    if os.path.isdir(cwd):                 # прошлый запуск – в архив, чтобы старый файл не сошёл за новый
        shutil.move(cwd, cwd + time.strftime("-old-%m%d-%H%M%S"))
    os.makedirs(cwd)
    open(os.path.join(cwd, "prompt.txt"), "w").write(prompt)
    for n in range(1, TRIES + 1):
        png = os.path.join(cwd, f"a{n}.png")
        for pauza in (90, 180, 300, 0):    # 429 – лимит запросов Codex, а не плохой кадр: ждём, попытку не тратим
            est = generate(ref, prompt, png, cwd)
            if est or not pauza or "429 Too Many" not in open(os.path.join(cwd, "codex.out")).read()[-1500:]:
                break
            time.sleep(pauza)
        if not est:
            log(f"TRY {target} #{n}: Codex не сохранил картинку")
            continue
        v, bad = judge(ref, png, m["name"], mech, cwd)
        if v is None or bad:
            log(f"TRY {target} #{n}: не прошла – {bad or 'нет вердикта'} ({(v or {}).get('notes', '')})")
            continue
        webp = os.path.join(OUT, f"{target}.webp")
        w, kb = to_webp(png, webp)
        open(os.path.join(cwd, "best.txt"), "w").write(f"a{n}.png\n{json.dumps(v, ensure_ascii=False)}\n")
        warn = []
        if w < W:
            warn.append(f"исходник {w}px, растянут")
        if not 60 <= kb <= 260:
            warn.append(f"вес {kb} КБ")
        log(f"OK {target}: {m['name']}, модель {v['same_model']}/10, попытка {n}, {kb} КБ" + (f" [{'; '.join(warn)}]" if warn else ""))
        return True
    log(f"FAIL {target}: {TRIES} попытки не прошли проверку, файл на сайте не тронут")
    return False


def dup_check():
    seen = {}
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".webp"):
            h = hashlib.md5(open(os.path.join(OUT, f), "rb").read()).hexdigest()
            if h in seen:
                log(f"DUP {f} = {seen[h]}")
            seen[h] = f


def main():
    os.makedirs(WORK, exist_ok=True)
    if sys.argv[1:2] == ["--judge"]:
        target, img = sys.argv[2], os.path.abspath(sys.argv[3])
        m, _, mech = build_prompt(target)
        cwd = os.path.join(WORK, "judge-" + target)
        os.makedirs(cwd, exist_ok=True)
        v, bad = judge(os.path.join(REFS, f"{m['brand']}-{m['slug']}.jpg"), img, m["name"], mech, cwd)
        print(json.dumps(v, ensure_ascii=False), "=>", bad or "PASS")
        return
    ok = 0
    for t in sys.argv[1:]:
        try:                               # одна цель упала – остальные идут
            ok += run(t)
        except Exception as e:
            log(f"FAIL {t}: ошибка {type(e).__name__}: {e}")
    dup_check()
    log(f"ИТОГ: {ok} из {len(sys.argv) - 1} прошли")


if __name__ == "__main__":
    main()
