#!/usr/bin/env python3
"""PalitosIA: escribe un tema y obtén un video educativo animado.

  python crear.py --tema "Cómo funciona el corazón" --duracion medio --formato horizontal
  python crear.py --guion guiones/ejemplo-temblor.json        (sin IA, con un guion ya escrito)
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

from palitos import guion as G, voz
from palitos.estado import avisar
from palitos.video import crear

RESPALDO = "gemma3:4b"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tema", default="")
    p.add_argument("--detalles", default="")
    p.add_argument("--guion")
    p.add_argument("--duracion", choices=list(G.PARTES), default="medio")
    p.add_argument("--formato", choices=["horizontal", "vertical"], default="horizontal")
    p.add_argument("--modelo", default="gemma3:12b")
    p.add_argument("--salida", default="salida")
    p.add_argument("--voces", default="voces")
    p.add_argument("--sin-musica", action="store_true")
    p.add_argument("--voz-prueba", action="store_true", help="voz robótica espeak-ng, solo para ensayos")
    a = p.parse_args()
    a.tema = re.sub(r"[*_#`]+", "", a.tema).strip()
    sal = Path(a.salida)
    sal.mkdir(parents=True, exist_ok=True)
    if re.fullmatch(r"guiones/[\w-]+\.json", a.tema.strip()) and Path(a.tema.strip()).exists():
        a.guion = a.tema.strip()  # guion ya escrito dentro del proyecto
    from palitos.banco import listos
    listo = None if a.guion else listos().get(a.tema.strip())
    if listo:
        print("· Este tema ya tiene guion completo.", flush=True)
        avisar("Preparando la voz", 45, True, tema=a.tema.strip(), titulo=listo["titulo"])
        G.ambientar(listo["escenas"], listo["escenas"][0]["fondo"])
        g = G.revisar(listo)
    elif a.guion:
        g = G.revisar(json.loads(Path(a.guion).read_text(encoding="utf-8")))
    elif a.tema.strip():
        from palitos.aprendizaje import ficha_de
        ficha = ficha_de(a.tema)
        pedido = a.tema.strip()[:300], a.duracion
        try:
            g = G.escribir(*pedido, a.modelo, a.detalles.strip()[:1500], ficha)
        except RuntimeError as e:
            if a.modelo == RESPALDO:
                raise
            print(f"! {e}. Pruebo con la IA de respaldo ({RESPALDO})…", flush=True)
            subprocess.run(["ollama", "pull", RESPALDO], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            g = G.escribir(*pedido, RESPALDO, a.detalles.strip()[:1500], ficha)
    else:
        p.error("falta --tema o --guion")
    if not a.guion:
        from palitos.contexto import contextualizar
        contextualizar(g, a.tema, libre=not listo)
    (sal / "guion.json").write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8")
    dur = crear(g, sal, a.formato, not a.sin_musica, a.voces, a.voz_prueba)
    desc = [g.get("descripcion", ""), ""]
    if g["fuentes"]:
        desc += ["Fuentes consultadas (Wikipedia, CC BY-SA 4.0):"] + [f"- {f['titulo']}: {f['url']}" for f in g["fuentes"]] + [""]
    desc += ["Dibujos: OpenMoji (openmoji.org), CC BY-SA 4.0. Guion y voz generados con inteligencia artificial.", "",
             " ".join("#" + "".join(p.capitalize() for p in e.split()) for e in g["etiquetas"])]
    (sal / "descripcion.txt").write_text("\n".join(desc).strip() + "\n", encoding="utf-8")
    (sal / "titulo.txt").write_text(g["titulo"], encoding="utf-8")
    (sal / "resultado.json").write_text(json.dumps({"titulo": g["titulo"], "segundos": round(dur, 1), "voz": voz.MOTOR["nombre"], "voz_respaldo": voz.MOTOR["respaldo"],
                                                   "vertical": a.formato == "vertical"}, ensure_ascii=False), encoding="utf-8")
    print(f"✔ Listo: «{g['titulo']}», {int(dur // 60)}:{int(dur % 60):02}", flush=True)


if __name__ == "__main__":
    main()
