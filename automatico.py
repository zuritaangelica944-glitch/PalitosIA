#!/usr/bin/env python3
"""Pasos de la fábrica automática: probar | decidir | publicar | registrar."""
import json
import os
import sys
import time
from pathlib import Path

from palitos import aprendizaje as ap
from palitos import facebook as fb

PEDIDO, RESULTADO, REGISTRO = Path("pedido.json"), Path("salida/resultado.json"), Path("salida/registro.json")
lee = lambda f: json.loads(f.read_text(encoding="utf-8"))
escribe = lambda f, d: f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def probar():
    p = fb.pagina()
    print(f"✔ Facebook conectado a la Página «{p[1]}»." if p else "Falta el secreto FACEBOOK_TOKEN.")
    return 0 if p else 1


def decidir():
    """Mide los videos anteriores y, si no hay tema pedido, elige uno."""
    p = lee(PEDIDO)
    if p["origen"] != "auto":
        return 0
    try:
        ap.actualizar()
    except fb.ErrorFacebook as e:
        print(f"! {e}")
    p.update(ap.decidir(p["modelo"], lee(Path("config.json"))))
    escribe(PEDIDO, p)
    return 0


def publicar():
    p, r = lee(PEDIDO), lee(RESULTADO)
    reg = {k: p.get(k) for k in ("tema", "categoria", "gancho", "formato", "duracion")}
    reg |= {"forma": f"{p['formato']} {p['duracion']}", "titulo": r["titulo"], "segundos": r["segundos"], "voz": r["voz"], "version": os.environ.get("TAG", "")}
    aviso = ""
    if not p.get("publicar"):
        aviso = "No se publicó en Facebook, como pediste."
    elif r["voz_respaldo"]:
        aviso = "No lo publiqué en Facebook porque la voz principal falló y quedó con la de respaldo."
    elif (hoy := sum(1 for v in ap.leer()["videos"] if v.get("fb_id") and time.time() - v["fecha"] < 86400)) >= lee(Path("config.json")).get("maximo_facebook_por_dia", 25):
        aviso = f"Ya van {hoy} publicados en Facebook en 24 horas; este queda guardado sin publicar para no pasar el límite."
    elif not os.environ.get("FACEBOOK_TOKEN", "").strip():
        aviso = "Facebook todavía no está conectado (mira el README)."
    else:
        try:
            f = fb.publicar("salida/video.mp4", r["titulo"], Path("salida/descripcion.txt").read_text(encoding="utf-8"), r["vertical"], r["segundos"], "salida/miniatura.jpg")
            reg |= {"fb_id": f["id"], "fb_tipo": f["tipo"], "fb_enlace": f["enlace"]}
            aviso = f"✅ Publicado en la Página **{f['pagina']}**: {f['enlace']}"
        except fb.ErrorFacebook as e:
            aviso = f"⚠️ No se pudo publicar en Facebook. {e}"
            Path("salida/facebook-fallo").touch()
    print(aviso)
    Path("salida/facebook.txt").write_text(aviso + "\n", encoding="utf-8")
    escribe(REGISTRO, reg)
    return 0


def registrar():
    """Guarda el video en la memoria, vuelve a medir y quita el tema usado de la lista."""
    ap.anotar(**lee(REGISTRO))
    try:
        ap.actualizar()
    except fb.ErrorFacebook as e:
        print(f"! {e}")
    ap.resumen()
    p = lee(PEDIDO)
    if p["origen"] == "lista":
        f = Path("temas.txt")
        ls = f.read_text(encoding="utf-8").splitlines()
        i = next((i for i, l in enumerate(ls) if l.strip() == p["linea"]), None)
        if i is not None:
            ls.pop(i)
            f.write_text("\n".join(ls) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    pasos = dict(probar=probar, decidir=decidir, publicar=publicar, registrar=registrar)
    if len(sys.argv) != 2 or sys.argv[1] not in pasos:
        sys.exit("Uso: python automatico.py " + " | ".join(pasos))
    try:
        sys.exit(pasos[sys.argv[1]]())
    except (fb.ErrorFacebook, RuntimeError) as e:
        sys.exit(f"✘ {e}")
