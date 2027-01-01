#!/usr/bin/env python3
"""Pasos de la fábrica automática: probar | decidir | publicar | registrar | turno | mover."""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from palitos import aprendizaje as ap
from palitos import calendario as cal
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
    """El video no sale de una vez: queda en el calendario con su turno."""
    p, r = lee(PEDIDO), lee(RESULTADO)
    reg = {k: p.get(k) for k in ("tema", "categoria", "gancho", "formato", "duracion")}
    reg |= {"forma": f"{p['formato']} {p['duracion']}", "titulo": r["titulo"], "segundos": r["segundos"], "voz": r["voz"], "vertical": r["vertical"], "version": os.environ.get("TAG", "")}
    if not p.get("publicar"):
        reg["omitido"], aviso = True, "Quedó guardado, sin publicarse en Facebook, como pediste."
    elif r["voz_respaldo"]:
        reg["omitido"], aviso = True, "No lo puse en el calendario porque la voz principal falló y quedó con la de respaldo."
    else:
        aviso = "Quedó en el calendario de Facebook. Mira la fecha en tu página."
    print(aviso)
    Path("salida/facebook.txt").write_text(aviso + "\n", encoding="utf-8")
    escribe(REGISTRO, reg)
    return 0


def turno():
    """Publica el video al que ya le llegó la hora (uno por vez) y acomoda el calendario."""
    h = ap.leer()
    salida = 0
    conectado = bool(os.environ.get("FACEBOOK_TOKEN", "").strip()) and cal.config().get("publicar_en_facebook")
    toca = [v for v in cal.pendientes(h) if v.get("programado", 9e12) <= time.time()]
    if toca and conectado:
        v = toca[0]
        print(f"· Publicando «{v['titulo']}»…", flush=True)
        try:
            base = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/download/{v['version']}/"
            for n in ("video.mp4", "miniatura.jpg"):
                urllib.request.urlretrieve(base + n, n)
            texto = json.loads(subprocess.run(["gh", "release", "view", v["version"], "--json", "body"], capture_output=True, text=True, check=True).stdout)["body"]
            f = fb.publicar("video.mp4", v["titulo"], texto, v.get("vertical", True), v["segundos"], "miniatura.jpg")
            v.update(fb_id=f["id"], fb_tipo=f["tipo"], fb_enlace=f["enlace"], publicado=int(time.time()))
            v.pop("fallo", None)
            print(f"✔ Publicado: {f['enlace']}")
        except (fb.ErrorFacebook, OSError, subprocess.CalledProcessError) as e:
            v["fallo"] = str(e)[:200]
            v["intentos"] = v.get("intentos", 0) + 1
            if v["intentos"] >= 3:  # no insiste para siempre con un video que Facebook rechaza
                v["omitido"] = True
            print(f"✘ {e}")
            salida = 1
    cal.programar(h)
    h["facebook"] = conectado
    ap.guardar(h)
    return salida


def mover():
    """Cambia un turno desde un mensaje «[Calendario] …» abierto en tu página."""
    h = ap.leer()
    campos = dict(re.findall(r"^(video|fecha)\s*:\s*(.+?)\s*$", os.environ.get("CUERPO", ""), flags=re.M | re.I))
    campos = {k.lower(): v for k, v in campos.items()}
    print(cal.mover(h, campos.get("video", ""), campos.get("fecha", "")))
    ap.guardar(h)
    return 0


def registrar():
    """Guarda el video en la memoria, vuelve a medir y quita el tema usado de la lista."""
    ap.anotar(**lee(REGISTRO))
    try:
        ap.actualizar()
    except fb.ErrorFacebook as e:
        print(f"! {e}")
    ap.resumen()
    h = ap.leer()
    cal.programar(h)
    h["facebook"] = bool(os.environ.get("FACEBOOK_TOKEN", "").strip()) and bool(cal.config().get("publicar_en_facebook"))
    ap.guardar(h)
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
    pasos = dict(probar=probar, decidir=decidir, publicar=publicar, registrar=registrar, turno=turno, mover=mover)
    if len(sys.argv) != 2 or sys.argv[1] not in pasos:
        sys.exit("Uso: python automatico.py " + " | ".join(pasos))
    try:
        sys.exit(pasos[sys.argv[1]]())
    except (fb.ErrorFacebook, RuntimeError) as e:
        sys.exit(f"✘ {e}")
