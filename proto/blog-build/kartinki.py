#!/usr/bin/env python3
"""Картинки первого экрана статей блога (метод proto/hero/gen.py: Codex imagegen по подписке).
Запуск из корня репо, отвязанно: nohup python3 proto/blog-build/kartinki.py [имя ...] &
Задания – kartinki.json: {"имя": {"ref": "путь от корня репо", "car": true|false, "action": "сцена по-английски"}}.
Готовое – img/hero/<имя>.webp 1672×941; PNG – .genimg/blog/."""
import json, os, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
os.chdir(REPO)                       # gen.py читает cars.json от текущей папки
sys.path.insert(0, os.path.join(REPO, "proto/hero"))
import gen  # noqa: E402

WORK = os.path.join(REPO, ".genimg/blog")
os.makedirs(WORK, exist_ok=True)
MECH = gen.MECHANIC.format(look=gen.LOOKS[0])
HANDS = "Hands must be anatomically correct with exactly five fingers, no deformed or extra fingers. "
LEFT = ("Composition: the LEFT third of the frame is deliberately empty, darker and uncluttered, showing only the shop "
        "floor and distant blurred background, so that text can be overlaid there. The main subject is on the right side.")
NOTEXT = ("Cars keep their native brand emblems in their native place, crisp and undistorted. License plates are blank. "
          "No other text, lettering, numbers or signage anywhere in the image. No watermark.")  # логотип марки остаётся всегда (Артём 26.12.2026)


def gen_scene(ref, prompt, dst, cwd):
    instr = ("Сгенерируй одно изображение встроенным imagegen, пропорции 16:9. Приложенное фото – настоящий интерьер "
             "автосервиса: передай его в imagegen как входное изображение-референс. Текст между маркерами передай в "
             "imagegen дословно, не перефразируй и не дополняй.\n\n=== НАЧАЛО ПРОМТА ===\n" + prompt +
             f"\n=== КОНЕЦ ПРОМТА ===\n\nСохрани результат как {dst}. API-ключи и scripts/image_gen.py не используй.")
    gen.codex(["-s", "workspace-write", "-i", ref], instr, cwd, dst + ".log")
    return os.path.exists(dst)


def main():
    jobs = json.load(open(os.path.join(os.path.dirname(__file__), "kartinki.json")))
    only = sys.argv[1:]
    for name, j in jobs.items():
        if only and name not in only:
            continue
        ref = os.path.join(REPO, j["ref"])
        action = j["action"] + " " + MECH
        if j["car"]:
            prompt = "\n\n".join([gen.SCENE, action, gen.CAR, gen.COMPOSITION.format(who=" and the mechanic are"),
                                  gen.CLEAN.format(hands=HANDS)])
        else:
            prompt = "\n\n".join([gen.SCENE, "The attached photo shows the real interior of this service centre: keep "
                                  "its materials, colours and lighting mood.", action, LEFT, HANDS + NOTEXT])
        dst = os.path.join(WORK, name + ".png")
        if not os.path.exists(dst):
            ok = (gen.generate if j["car"] else gen_scene)(ref, prompt, dst, WORK)
            print(name, "OK" if ok else "FAIL", flush=True)
            if not ok:
                continue
        out = os.path.join(REPO, "img/hero", name + ".webp")
        print("webp", out, gen.to_webp(dst, out), flush=True)
    print("ГОТОВО", flush=True)


if __name__ == "__main__":
    main()
