#!/usr/bin/env python3
"""Crea varias voces originales de narrador para que elijas la que más te guste."""
import argparse
from pathlib import Path

from palitos import voz

p = argparse.ArgumentParser()
p.add_argument("--personaje", choices=["A", "B"], default="A")
p.add_argument("--descripcion", default="")
p.add_argument("--cantidad", type=int, default=4)
a = p.parse_args()
sal = Path("muestras")
sal.mkdir(exist_ok=True)
for i in range(1, a.cantidad + 1):
    print(f"· Voz {i} de {a.cantidad}…", flush=True)
    voz.disenar(a.personaje, sal / f"voz-{a.personaje}-{i}.wav", a.descripcion, 11 if i == 1 else 1000 * i + 11)
