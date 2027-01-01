"""Del guion (diccionario) al MP4 con voz, música, subtítulos y miniatura."""
import multiprocessing as mp
import os
import re
import subprocess
from pathlib import Path

import numpy as np
import skia

from . import voz
from .estado import avisar
from .escenas import TIPOS, limpio, trocear

FPS = 60
MINIMO = 72  # segundos; ningún video sale por debajo de 60
CORTE = .5  # duración de la transición
TAM = {"horizontal": (1920, 1080), "vertical": (1080, 1920)}


def frases_de(texto):
    ps = [p.strip() for p in re.split(r"(?<=[.!?…])\s+(?=[¿¡A-ZÁÉÍÓÚÑ0-9\"«])", texto.strip()) if p.strip()]
    out = []
    for p in ps:
        if out and (len(p) < 18 or len(out[-1]) < 18):
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def locutar(guion, tmp, carpeta_voces, prueba):
    """Devuelve, por escena, sus frases con tiempos exactos y las pistas de audio."""
    motor = voz.elegir_motor(prueba)
    try:
        return _locutar(guion, tmp, carpeta_voces)
    except Corto:
        raise
    except Exception as e:
        if motor in ("prueba", "piper"):
            raise
        # se rehace TODO con la voz de respaldo, para no mezclar voces en un mismo video
        print(f"! La voz «{motor}» falló: {e}\n! Uso la voz de respaldo; este video no se publicará solo.", flush=True)
        voz.MOTOR.update(nombre="piper", respaldo=True)
        return _locutar(guion, tmp, carpeta_voces)
    finally:
        voz.liberar()


def _locutar(guion, tmp, carpeta_voces):
    # 1. grabar todas las frases
    escenas, n = [], 0
    total = sum(len(frases_de(d.get("narracion", ""))) + len(d.get("dialogo") or []) for d in guion["escenas"]) or 1
    for d in guion["escenas"]:
        lineas = [("N", x) for x in frases_de(d.get("narracion", ""))]
        if d["tipo"] == "dialogo" and d.get("dialogo"):
            lineas += [(l["quien"], l["texto"]) for l in d["dialogo"]]
        grabadas = []
        for quien, tx in lineas:
            if not re.search(r"\w", tx):
                continue
            grabadas.append((quien, tx, voz.hablar(tx, "B" if quien == "B" else "A", tmp / f"v{n:03}.wav", carpeta_voces)))
            n += 1
            avisar("Grabando la voz", 50 + 28 * n // total)
        escenas.append((d, grabadas))

    # 2. medir; si falta para el mínimo, hablar un poco más pausado y dejar respirar cada frase
    def largo(pausa, cola):
        return sum(max(CORTE + .12 + sum(len(a) / voz.FS + pausa for *_, a in g) + cola, 2.6) for _, g in escenas)
    pausa, cola = .30, .6
    if largo(pausa, cola) < MINIMO:
        habla = sum(len(a) for _, g in escenas for *_, a in g) / voz.FS
        ritmo = max(.90, habla / (habla + MINIMO - largo(pausa, cola)))
        escenas = [(d, [(q, tx, voz.pausar(a, ritmo, tmp)) for q, tx, a in g]) for d, g in escenas]
        while largo(pausa, cola) < MINIMO + .5 and pausa < .75:
            pausa, cola = pausa + .03, cola + .05
    seg = largo(pausa, cola)
    print(f"  duración: {seg:.0f} segundos", flush=True)
    if seg < 60:
        raise Corto(f"El guion solo alcanza para {seg:.0f} segundos")

    # 3. línea de tiempo
    plan, pistas, T = [], [], 0.0
    for d, g in escenas:
        t, frases = CORTE + .12, []
        for quien, tx, a in g:
            pistas.append((T + t, a))
            dur = len(a) / voz.FS
            frases.append((t, t + dur, quien, tx, voz.envolvente(a, FPS)))
            t += dur + pausa
        dur = round(max(t + cola, 2.6) * FPS) / FPS
        plan.append((d, frases, dur, T))
        T += dur
    return plan, pistas, T


class Corto(RuntimeError):
    """El guion no llega al minuto."""


def _montar(plan, W, H):
    return [(TIPOS[d["tipo"]](d, fr, dur, W, H, i, FPS), t0, dur) for i, (d, fr, dur, t0) in enumerate(plan)]


def cuadro(c, escenas, t, W):
    i = 0
    while i + 1 < len(escenas) and escenas[i + 1][1] <= t + 1e-6:
        i += 1
    e, t0, _ = escenas[i]
    k = (t - t0) / CORTE
    if i and k < 1:
        k = max(0, k)
        k = k * k * k * (k * (6 * k - 15) + 10)  # arranca y frena suave
        ant, a0, _ = escenas[i - 1]
        for esc, tt, dx in ((ant, t - a0, -W * k), (e, t - t0, W * (1 - k))):
            c.save()
            c.translate(dx, 0)
            c.clipRect(skia.Rect.MakeWH(W, e.H))
            esc.pintar(c, tt)
            c.restore()
    else:
        e.pintar(c, t - t0)


def _tramo(args):
    plan, W, H, a, b, ruta, preset = args
    escenas = _montar(plan, W, H)
    px = np.zeros((H, W, 4), np.uint8)
    sup = skia.Surface(px)
    c = sup.getCanvas()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", preset, "-crf", "21", "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "1", str(ruta)], stdin=subprocess.PIPE)
    for n in range(a, b):
        cuadro(c, escenas, n / FPS, W)
        ff.stdin.write(px.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falló al codificar un tramo")
    return str(ruta)


def imagen(plan, W, H, t, ruta):
    sup = skia.Surface(W, H)
    cuadro(sup.getCanvas(), _montar(plan, W, H), t, W)
    sup.makeImageSnapshot().save(str(ruta), skia.kJPEG if str(ruta).endswith("jpg") else skia.kPNG)


def _hms(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitulos(plan, ruta):
    out, n = [], 1
    for _, frases, _, t0 in plan:
        for a, b, _, tx, _ in frases:
            tr = trocear(tx, 62)
            tot, ac = sum(len(x) + 4 for x in tr), 0
            for x in tr:
                i = a + (b - a) * ac / tot
                ac += len(x) + 4
                out.append(f"{n}\n{_hms(t0 + i)} --> {_hms(t0 + a + (b - a) * ac / tot)}\n{x}\n")
                n += 1
    Path(ruta).write_text("\n".join(out), encoding="utf-8")


def crear(guion, salida, formato="horizontal", musica=True, carpeta_voces="voces", prueba=False, preset="medium"):
    salida = Path(salida)
    tmp = salida / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    W, H = TAM[formato]
    print("· Grabando la voz…", flush=True)
    plan, pistas, T = locutar(guion, tmp, carpeta_voces, prueba)
    escenas = _montar(plan, W, H)
    efectos = [(t0 + t, tipo, d) for e, t0, _ in escenas for t, tipo, d in e.efectos]
    voz.mezclar(T, pistas, efectos, tmp / "audio.wav", musica)
    subtitulos(plan, salida / "subtitulos.srt")
    avisar("Dibujando la animación", 80, True)
    print(f"· Dibujando {T:.0f} segundos de animación…", flush=True)
    imagen(plan, W, H, min(plan[0][2] - .1, 2.6), salida / "miniatura.jpg")
    total = round(T * FPS)
    k = max(1, os.cpu_count() or 1)
    trozos = max(k, total // 600)
    cortes = [total * i // trozos for i in range(trozos + 1)]
    tareas = [(plan, W, H, a, b, tmp / f"t{i:03}.mp4", preset) for i, (a, b) in enumerate(zip(cortes, cortes[1:])) if b > a]
    with mp.get_context("spawn").Pool(k) as pool:
        for i, _ in enumerate(pool.imap(_tramo, tareas), 1):
            print(f"  {i * 100 // len(tareas)}%", flush=True)
            avisar("Dibujando la animación", 80 + 16 * i // len(tareas))
    (tmp / "lista.txt").write_text("".join(f"file '{t[5].name}'\n" for t in tareas))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(tmp / "lista.txt"), "-i", str(tmp / "audio.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(salida / "video.mp4")], check=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    return T
