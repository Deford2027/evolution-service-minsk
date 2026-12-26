#!/usr/bin/env python3
"""Кадр первого экрана «Замена лобового стекла» через proto/hero/gen.py (Codex по подписке), от фото Zeekr X. Запуск из рабочей папки с cars.json."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'hero'))
import gen
m = gen.CARS['models'][0]
SC = ("Main subject placed on the RIGHT half of the frame: a car in the workshop and two mechanics. The two mechanics, one on each side of the bonnet, "
      "carefully lower a new clear windshield onto the car's empty windshield frame, holding the glass with black suction-cup handles. "
      "The car stays clearly recognisable, its front three-quarter view visible. Both mechanics: "
      + gen.MECHANIC.format(look='about 35 years old with short dark hair'))
gen.resolve = lambda t: (m, SC, True)
gen.os.makedirs(gen.WORK, exist_ok=True)
sys.exit(0 if gen.run('windshield-replacement') else 1)
