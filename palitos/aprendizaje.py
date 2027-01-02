"""La memoria de la app: mide cada video, compara y decide qué hacer después.

No reentrena la IA. Lleva la cuenta de qué temas, ganchos y formatos rinden más, repite lo que
funciona y reserva una parte para probar cosas nuevas (muestreo de Thompson).
"""
import json
import math
import random
import re
import statistics as st
import time
from pathlib import Path

from . import facebook as fb
from .banco import BANCO, listos
from .palabras import _norm, _raiz

RAIZ = Path(__file__).resolve().parent.parent
HISTORIAL = RAIZ / "datos" / "historial.json"
DIA = 86400
EDAD_JUSTA = 2.5  # todos los videos se comparan con sus vistas a esta edad (días)

CATEGORIAS = {
    "riesgos": "riesgos laborales y seguridad en el trabajo: accidentes comunes y cómo evitarlos",
    "salud": "salud y bienestar en el trabajo y la vida diaria: prevención, hábitos y primeros auxilios básicos",
    "vida": "cualquier riesgo para la salud y la seguridad en la vida diaria: casa, calle, cocina, niños, clima, alimentos, enfermedades comunes, accidentes y cómo prevenirlos o actuar",
    "empresa": "educación empresarial: liderazgo, finanzas básicas, productividad, servicio al cliente y calidad",
    "educacion": "cómo funcionan las cosas: ciencia, aprendizaje, dinero y tecnología explicados fácil"}
GANCHOS = {
    "pregunta": "Empieza con una pregunta que el espectador se haya hecho alguna vez.",
    "sorpresa": "Empieza con un hecho verdadero y muy sorprendente sobre el tema.",
    "error": "Empieza con un error o mito que casi todos creen, y promete aclararlo.",
    "situacion": "Empieza poniendo al espectador dentro de una situación concreta: imagina que…",
    "reto": "Empieza retando al espectador a adivinar la respuesta antes del final."}


def leer():
    try:
        return json.loads(HISTORIAL.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"videos": []}


def guardar(h):
    HISTORIAL.parent.mkdir(exist_ok=True)
    HISTORIAL.write_text(json.dumps(h, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def anotar(**video):
    h = leer()
    h["videos"].append({"fecha": int(time.time()), "medidas": [], **video})
    guardar(h)


# ------------------------------------------------------------------ medir
def actualizar():
    """Lee en Facebook los resultados de los videos de los últimos 60 días."""
    p = fb.pagina()
    if not p:
        print("· Sin Facebook conectado: todavía no hay vistas que medir.", flush=True)
        return
    h, ahora, n = leer(), time.time(), 0
    for v in h["videos"]:
        edad = (ahora - v.get("publicado", v["fecha"])) / DIA
        if not v.get("fb_id") or edad > 60 or edad < .5:
            continue
        try:
            m = fb.medir(v["fb_id"], v.get("fb_tipo", "video"), p[2])
        except fb.ErrorFacebook as e:
            print(f"  no pude medir «{v['titulo']}»: {e}", flush=True)
            continue
        v["medidas"] = [x for x in v["medidas"] if x["dias"] < 8][-10:] + [{"dias": round(edad, 1), **m}]
        n += 1
    guardar(h)
    print(f"· Resultados actualizados: {n} videos.", flush=True)


def nota(v):
    """Qué tan bien le fue: vistas + interacción + cuánto se quedó la gente. None si aún es pronto."""
    ms = [m for m in v["medidas"] if m["dias"] >= EDAD_JUSTA and "vistas" in m]
    if not ms:
        return None
    m = min(ms, key=lambda x: x["dias"])
    ret = min(1.2, m.get("ms_vistos", 0) / 1000 / max(1, v.get("segundos", 60)))
    return math.log1p(m["vistas"]) + .4 * math.log1p(m.get("me_gusta", 0) + 3 * m.get("charla", 0)) + 1.5 * ret


def _elegir(opciones, campo, azar):
    """Thompson: gana casi siempre lo que mejor rinde, pero lo poco probado también recibe turnos."""
    datos = [(v.get(campo), nota(v)) for v in leer()["videos"]]
    datos = [(c, n) for c, n in datos if n is not None]
    todas = [n for _, n in datos] or [0.0]
    media, desv = st.fmean(todas), max(.5, st.pstdev(todas))
    mejor, top = None, -1e9
    for o in opciones:
        ns = [n for c, n in datos if c == o]
        esperado = (sum(ns) + 1.5 * media) / (len(ns) + 1.5)
        x = azar.gauss(esperado, desv / math.sqrt(len(ns) + 1))
        if x > top:
            mejor, top = o, x
    return mejor


def _parecido(a, b):
    pal = lambda t: {_raiz(p) for p in _norm(t).split() if len(p) > 3 and p not in ("porque", "como", "para", "cuando", "hacer", "sobre", "esto", "nuestro", "nuestra")}
    x, y = pal(a), pal(b)
    return len(x & y) / max(1, min(len(x), len(y)))


def ficha_de(tema):
    """Si el tema está en el banco propio, devuelve sus datos verificados."""
    mejor = max(BANCO, key=lambda b: _parecido(b["tema"], tema))
    if not mejor["hechos"]:
        return None
    return mejor if _parecido(mejor["tema"], tema) >= .6 else None


def _ranking(h):
    ns = sorted(((nota(v), v) for v in h["videos"] if nota(v) is not None), key=lambda x: -x[0])
    linea = lambda v: f"- «{v['titulo']}» ({v['medidas'][-1].get('vistas', 0)} vistas)"
    k = max(1, len(ns) // 3) if len(ns) >= 3 else 0
    return [linea(v) for _, v in ns[:min(5, k)]], [linea(v) for _, v in ns[-min(4, k):]] if k else []


def decidir(modelo, config, semilla=None):
    """Elige categoría, gancho y formato con los resultados, y le pide a la IA un tema nuevo."""
    from .guion import _S, _lista, _obj, preguntar
    azar = random.Random(semilla)
    h = leer()
    h = {**h, "videos": [v for v in h["videos"] if not v.get("rehacer")]}
    cats = [c for c in config.get("categorias") or CATEGORIAS if c in CATEGORIAS] or list(CATEGORIAS)
    # mientras queden guiones completos sin usar, se trabaja con esas categorías
    vistos = [v["tema"] for v in h["videos"]]
    escritos = listos()
    con_guion = {b["categoria"] for b in BANCO if b["tema"] in escritos and b["tema"] not in vistos} & set(cats)
    cats = [c for c in cats if c in con_guion] or cats
    ult = [v.get("categoria") for v in h["videos"][-2:]]
    if len(ult) == 2 and ult[0] == ult[1] and len(cats) > 1:  # no más de dos seguidos de lo mismo
        cats = [c for c in cats if c != ult[0]]
    cat = _elegir(cats, "categoria", azar)
    gan = _elegir(list(GANCHOS), "gancho", azar)
    forma = _elegir(config.get("formatos") or ["vertical reel"], "forma", azar)
    bien, mal = _ranking(h)
    hechos = [v["tema"] for v in h["videos"]] + [v["titulo"] for v in h["videos"]]
    formato, duracion = forma.split()
    detalles = GANCHOS[gan] + (" Los videos que más gustaron en esta página: " + "; ".join(b[2:] for b in bien[:3]) + ". Usa un tono parecido." if bien else "")
    listo = lambda tema: {"tema": tema, "detalles": detalles, "categoria": cat, "gancho": gan, "formato": formato, "duracion": duracion, "forma": forma}
    # primero, los temas propios con datos verificados; cuando se acaban, la IA propone nuevos
    libres = [b["tema"] for b in BANCO if b["categoria"] == cat and max((_parecido(b["tema"], x) for x in hechos), default=0) < .75]
    if libres:
        tema = azar.choice([t for t in libres if t in escritos] or libres)
        print(f"· Decisión de hoy: {tema} [{cat} · gancho {gan} · {forma}]", flush=True)
        return listo(tema)
    msj = f"""Eres quien decide los temas de una página educativa.
NICHO: {config.get('nicho') or 'curiosidades y situaciones de la vida diaria, explicadas fácil'}
PÚBLICO: {config.get('publico') or 'personas de habla hispana de todas las edades'}
CATEGORÍA DE HOY: {cat} ({CATEGORIAS[cat]})
""" + (f"\nLO QUE MÁS HA GUSTADO:\n" + "\n".join(bien) + "\n\nLO QUE MENOS:\n" + "\n".join(mal) + "\nFíjate en qué tienen en común los que gustaron (tipo de pregunta, cercanía, sorpresa) y aplícalo a temas NUEVOS.\n" if bien else "") + (
        "\nYA HECHOS, NO REPETIR:\n" + "\n".join("- " + t for t in dict.fromkeys(v["tema"] for v in h["videos"][-40:])) + "\n" if h["videos"] else "") + """
Propón 6 temas. Cada uno: una sola idea concreta, que dé curiosidad inmediata, que se pueda explicar con dibujos y cuya respuesta esté bien establecida.
Lo que el tema da por hecho tiene que ser VERDAD: nada de «por qué las cosas pesan menos frías», porque no es cierto.
Escribe solo el tema, en una línea corta, sin asteriscos ni explicación.
Evita política, religión, noticias, personas reales, tragedias, diagnósticos, tratamientos, recomendaciones de inversión y cualquier cosa peligrosa de imitar."""
    for _ in range(4):
        ops = preguntar(modelo, msj, _obj(temas=_lista(_S, 6, 6)), .9, 500)["temas"]
        ops = [re.sub(r"^\W*\d*[.)]?\s*", "", re.sub(r"[*_#`]+", "", t)).strip() for t in ops]
        ops = [re.split(r"(?<=\?)|\. |: (?=[A-Z])", t)[0].strip().rstrip("?").strip() for t in ops]
        nuevos = [t for t in ops if len(t) > 8 and max((_parecido(t, x) for x in hechos), default=0) < .6]
        if nuevos:  # un tema que parte de algo falso termina enseñando algo falso
            r = preguntar(modelo, "Eres un profesor muy estricto. Para cada tema, di si lo que da por hecho es cierto según la ciencia o la experiencia común. Ante la duda, cierto=false.\n" + "\n".join(f"[{i}] {t}" for i, t in enumerate(nuevos)),
                          _obj(juicios=_lista(_obj(tema={"type": "integer"}, razon=_S, cierto={"type": "boolean"}), len(nuevos), len(nuevos))), .1, 900)["juicios"]
            si = {j["tema"] for j in r if j.get("cierto")}
            nuevos = [t for i, t in enumerate(nuevos) if i in si]
        if nuevos:
            break
    if not nuevos:
        raise RuntimeError("La IA solo propuso temas repetidos o dudosos; el vigilante lo intenta de nuevo en un rato")
    print(f"· Decisión de hoy: {nuevos[0]} [{cat} · gancho {gan} · {forma}]", flush=True)
    return listo(nuevos[0])


def resumen():
    """Lo aprendido, en datos simples para la página web."""
    h = leer()
    out = {}
    for campo in ("categoria", "gancho", "forma"):
        g = {}
        for v in h["videos"]:
            if nota(v) is not None and v.get(campo):
                g.setdefault(v[campo], []).append(v["medidas"][-1].get("vistas", 0))
        out[campo] = sorted(({"nombre": k, "videos": len(x), "vistas": round(st.fmean(x))} for k, x in g.items()), key=lambda x: -x["vistas"])
    h["aprendido"] = out
    guardar(h)
