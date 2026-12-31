"""El guionista: una IA abierta que corre dentro de la máquina de GitHub (Ollama, sin claves).

1. Busca información del tema en Wikipedia para no inventar.
2. Planea el video.
3. Escribe las escenas parte por parte.
4. Revisa y corrige el formato para que siempre se pueda dibujar.
"""
import json
import os
import re
import urllib.parse
import urllib.request

from .escenas import FONDOS, TIPOS, limpio
from .muneco import EMOCIONES, POSES

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
WIKI = os.environ.get("WIKI_URL", "https://es.wikipedia.org/w/api.php")
PARTES = {"reel": 1, "corto": 2, "medio": 4, "largo": 7}   # partes del video, cada una con 3 escenas
POR_PARTE = 3

DIBUJOS = """house, school, hospital, bank, factory, office building, classical building, castle, church, tent, cityscape, world map, earth, compass,
mountain, volcano, desert, beach with umbrella, water wave, droplet, cloud, cloud with rain, cloud with lightning, sun, crescent moon, star, ringed planet, milky way,
rocket, satellite, telescope, microscope, test tube, dna, atom symbol, magnet, gear, light bulb, battery, high voltage, electric plug, fire, snowflake, thermometer, rainbow, tornado,
seedling, deciduous tree, palm tree, cactus, sunflower, leaf fluttering in wind, dog, cat, cow, horse, bird, fish, whale, shark, butterfly, honeybee, ant, spider, snake, frog, t rex, sauropod, mammoth,
red heart, brain, lungs, stomach, liver, kidney, intestine, tooth, bone, eye, ear, drop of blood, microbe, pill, syringe, stethoscope, adhesive bandage, headache, zzz,
red apple, banana, carrot, leafy green, bread, egg, cheese wedge, meat on bone, cooked rice, glass of milk, plastic bottle, hot beverage, candy, salt, pot of food,
money bag, coin, dollar banknote, credit card, receipt, chart increasing, chart decreasing, bar chart, balance scale, briefcase, handshake, trophy, bullseye, shopping cart, package,
book, books, open book, pencil, memo, clipboard, page facing up, scroll, graduation cap, artist palette, musical note, camera, television, radio, mobile phone, laptop, robot, wifi, chats, envelope,
key, locked, shield, warning, stop sign, check mark button, cross mark, red question mark, alarm clock, hourglass not done, calendar, magnifying glass tilted left, puzzle piece, link, hammer, wrench, scissors, ladder,
automobile, bus, bicycle, motorcycle, airplane, sailboat, train, traffic light, motorway, bed, chair, door, window, shower, soap, toothbrush, broom, wastebasket, recycling symbol, umbrella, backpack, running shoe, soccer ball,
crown, crossed swords, great pyramid of giza, amphora, family, baby, people hugging, speaking head, loudspeaker, collaboration, first aid kit, flashlight, fire extinguisher, elevator, stairway, earthquake, flood"""

SISTEMA = """Eres el guionista de un canal educativo en español latino. Tus videos son animaciones de muñequitos de palitos que explican cualquier tema o situación de forma clara, correcta y entretenida, para cualquier edad.

Reglas de contenido:
- Explica de verdad: el porqué, el cómo y un ejemplo de la vida diaria. Nada de relleno ni frases vacías.
- Usa los DATOS DE CONSULTA cuando tengan que ver con el tema. Si no estás seguro de una cifra, una fecha o un nombre, no lo pongas.
- Si el tema es de salud, dinero, leyes o emergencias, da información general y recomienda acudir a un profesional o a las autoridades.
- Español neutro, trato de tú, frases cortas que suenen naturales en voz alta. Escribe los números en palabras dentro de la narración. Sin emojis, sin asteriscos, sin paréntesis.
- No te presentes ni saludes en medio del video. No repitas lo ya dicho."""

TIPOS_DESC = """Tipos de escena que puedes usar:
- explica: un personaje explica con 1 a 4 dibujos. La más usada.
- actua: el personaje VIVE la situación (usa "accion" y "emocion", 1 o 2 dibujos, y "personajes" de 1 a 3).
- pasos: proceso u orden de 3 a 4 pasos, un dibujo por paso.
- compara: exactamente 2 dibujos, uno frente al otro.
- dato: una cifra o palabra clave muy grande en "cifra" (máximo 14 letras) y 1 dibujo.
- dialogo: dos personajes conversan; pon de 2 a 4 líneas cortas en "dialogo" (quien "A" o "B") y deja "narracion" vacía."""


# ------------------------------------------------------------------ conexiones
def _json(url, datos=None, espera=60):
    req = urllib.request.Request(url, data=json.dumps(datos).encode() if datos else None,
                                 headers={"Content-Type": "application/json", "User-Agent": "PalitosIA/1.0 (videos educativos; GitHub Actions)"})
    with urllib.request.urlopen(req, timeout=espera) as r:
        return json.load(r)


def preguntar(modelo, mensaje, esquema, temp=.6, largo=2200):
    """Le pide a la IA una respuesta con forma exacta (JSON)."""
    error = None
    for intento in range(3):
        try:
            r = _json(f"{OLLAMA}/api/chat", {
                "model": modelo, "stream": False, "format": esquema, "keep_alive": "2h",
                "messages": [{"role": "system", "content": SISTEMA}, {"role": "user", "content": mensaje}],
                "options": {"temperature": temp + .1 * intento, "num_ctx": 8192, "num_predict": largo, "repeat_penalty": 1.05}}, 5400)
            return json.loads(r["message"]["content"])
        except (ValueError, KeyError, OSError) as e:
            error = e
            print(f"  la IA respondió mal ({type(e).__name__}); reintento {intento + 1}", flush=True)
    raise RuntimeError(f"La IA no logró responder: {error}")


def consultar(busquedas):
    """Resumen de los artículos de Wikipedia más cercanos al tema."""
    textos, fuentes = [], []
    for b in busquedas[:3]:
        try:
            q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": b, "srlimit": 1, "format": "json"})
            hay = _json(f"{WIKI}?{q}")["query"]["search"]
            if not hay or hay[0]["title"] in [f["titulo"] for f in fuentes]:
                continue
            titulo = hay[0]["title"]
            q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "titles": titulo, "format": "json", "redirects": 1})
            pag = next(iter(_json(f"{WIKI}?{q}")["query"]["pages"].values()))
            tx = re.sub(r"\n+", "\n", re.sub(r"=+ ?(Véase también|Referencias|Bibliografía|Enlaces externos|Notas).*", "", pag.get("extract", ""), flags=re.S)).strip()
            if len(tx) > 200:
                textos.append(f"[{titulo}]\n{tx[:2600]}")
                fuentes.append({"titulo": titulo, "url": "https://es.wikipedia.org/wiki/" + urllib.parse.quote(titulo.replace(" ", "_"))})
        except Exception as e:
            print(f"  no pude consultar «{b}»: {e}", flush=True)
    return "\n\n".join(textos), fuentes


# ------------------------------------------------------------------ esquemas
_S = {"type": "string"}


def _obj(**p):
    return {"type": "object", "properties": p, "required": list(p)}


def _lista(x, a, b):
    return {"type": "array", "items": x, "minItems": a, "maxItems": b}


_ELEM = _obj(dibujo=_S, texto=_S)
_ESCENA = _obj(tipo={"type": "string", "enum": ["explica", "actua", "pasos", "compara", "dato", "dialogo"]},
               titulo=_S, narracion=_S, elementos=_lista(_ELEM, 1, 4),
               accion={"type": "string", "enum": list(POSES)}, emocion={"type": "string", "enum": list(EMOCIONES)},
               fondo={"type": "string", "enum": list(FONDOS)}, personajes={"type": "integer", "enum": [1, 2, 3]}, cifra=_S,
               dialogo=_lista(_obj(quien={"type": "string", "enum": ["A", "B"]}, texto=_S), 0, 4))


# ------------------------------------------------------------------ escritura
def escribir(tema, duracion="medio", modelo="gemma3:12b", detalles=""):
    n = PARTES[duracion]
    pedido = f"TEMA DEL VIDEO: {tema}" + (f"\nINDICACIONES: {detalles}" if detalles else "")
    print("· Investigando el tema…", flush=True)
    try:
        b = preguntar(modelo, f"{pedido}\n\nEscribe de 2 a 3 búsquedas cortas (1 a 4 palabras, en español) para encontrar en una enciclopedia los conceptos clave de este tema.",
                      _obj(busquedas=_lista(_S, 2, 3)), .2, 200)["busquedas"]
    except (RuntimeError, KeyError):
        b = [tema]
    datos, fuentes = consultar(b)
    base = f"{pedido}\n\nDATOS DE CONSULTA:\n{datos or '(sin datos: usa solo conocimientos generales y bien establecidos)'}\n\n"

    print("· Planeando el video…", flush=True)
    plan = preguntar(modelo, base + f"""Planea el video. Devuelve:
- titulo: atractivo y honesto, máximo 45 letras.
- gancho: 2 frases cortas. La primera, de máximo 12 palabras, debe atrapar en 3 segundos; la segunda dice qué se va a descubrir. Nada de «hola» ni «bienvenidos».
- dibujos_portada: 3 palabras en inglés de objetos que representen el tema.
- partes: exactamente {n} partes en orden lógico (qué es, por qué o cómo pasa, ejemplos, qué hacer…). Cada una con "titulo" y "puntos" (2 o 3 ideas concretas y correctas). Que no se repitan.
- resumen: 3 o 4 ideas finales de máximo 6 palabras, cada una con un "dibujo" en inglés.
- despedida: 1 frase que invite a aplicar lo aprendido.
- descripcion: 2 frases para la descripción del video.
- etiquetas: 6 palabras clave.""",
                     _obj(titulo=_S, gancho=_S, dibujos_portada=_lista(_S, 3, 3), partes=_lista(_obj(titulo=_S, puntos=_lista(_S, 2, 3)), n, n),
                          resumen=_lista(_ELEM, 3, 4), despedida=_S, descripcion=_S, etiquetas=_lista(_S, 4, 8)), .5)

    escenas = [{"tipo": "portada", "titulo": plan["titulo"], "narracion": plan["gancho"],
                "elementos": [{"dibujo": d, "texto": ""} for d in plan["dibujos_portada"]], "dialogo": []}]
    indice = "\n".join(f"{i}. {p['titulo']}: {'; '.join(p['puntos'])}" for i, p in enumerate(plan["partes"], 1))
    usados = []
    for i, p in enumerate(plan["partes"], 1):
        print(f"· Escribiendo la parte {i} de {n}…", flush=True)
        r = preguntar(modelo, base + f"""PLAN COMPLETO:
{indice}

{TIPOS_DESC}

DIBUJOS DISPONIBLES (usa estos nombres en inglés en "dibujo"; si ninguno sirve, escribe otro objeto concreto en inglés):
{DIBUJOS}

LO ÚLTIMO QUE SE DIJO: {escenas[-1].get('narracion') or 'un diálogo sobre lo anterior'}
TIPOS YA USADOS: {', '.join(usados[-4:]) or 'ninguno'}

Escribe SOLO la parte {i}: «{p['titulo']}». Son exactamente {POR_PARTE} escenas seguidas, de tipos variados, que desarrollen: {'; '.join(p['puntos'])}.
En cada escena:
- titulo: máximo 28 letras.
- narracion: lo que dice la voz, de 2 a 3 frases (25 a 45 palabras), que continúe con lo anterior.
- elementos: dibujos que muestren justo lo que se narra, en el mismo orden. "texto" es un letrero en español de 1 a 3 palabras que aparezca también en la narración.
- accion y emocion: lo que hace y siente el personaje en ese momento.
- fondo: el lugar donde ocurre.
- cifra: vacía, salvo en "dato".
- dialogo: vacío, salvo en "dialogo".""", _obj(escenas=_lista(_ESCENA, POR_PARTE, POR_PARTE)), .6)
        nuevas = [e for e in (revisar_escena(x) for x in r.get("escenas", [])) if e]
        usados += [e["tipo"] for e in nuevas]
        escenas += nuevas
    revisar_datos(modelo, base, escenas)
    try:  # liberar la memoria de la IA antes de dibujar
        _json(f"{OLLAMA}/api/generate", {"model": modelo, "keep_alive": 0}, 60)
    except Exception:
        pass
    if duracion != "reel":
        escenas.append({"tipo": "resumen", "titulo": "Recuerda", "narracion": "Para terminar, recuerda: " + _enumerar([x["texto"] for x in plan["resumen"]]) + ".",
                        "elementos": plan["resumen"], "accion": "senala", "emocion": "feliz", "fondo": "nada"})
    escenas.append({"tipo": "cierre", "titulo": "¡Hasta pronto!", "narracion": plan["despedida"], "elementos": []})
    return revisar({"titulo": plan["titulo"], "descripcion": plan["descripcion"], "etiquetas": plan["etiquetas"], "fuentes": fuentes, "escenas": escenas})


# ------------------------------------------------------------------ revisión
def revisar_datos(modelo, base, escenas):
    """Segunda lectura: la IA busca errores en su propio guion y los corrige."""
    print("· Revisando los datos del guion…", flush=True)
    lista = "\n".join(f"[{i}] {e['narracion'] or ' / '.join(l['texto'] for l in e['dialogo'])}" for i, e in enumerate(escenas))
    try:
        r = preguntar(modelo, base + f"""Eres un corrector muy exigente. Este es el guion, escena por escena:
{lista}

Busca SOLO problemas reales: datos falsos o que contradicen los datos de consulta, cifras dudosas, consejos peligrosos, ideas repetidas, frases sin sentido o errores de español.
Por cada escena con problemas devuelve su número, el problema y la narración completa corregida, con un largo parecido. Si todo está bien, devuelve la lista vacía.""",
                      _obj(correcciones=_lista(_obj(escena={"type": "integer"}, problema=_S, narracion=_S), 0, 8)), .1, 1500)
    except RuntimeError as e:
        print(f"  no se pudo revisar: {e}", flush=True)
        return
    for c in r.get("correcciones") or []:
        try:
            e, nueva = escenas[c["escena"]], _voz(c["narracion"])
        except (IndexError, KeyError, TypeError):
            continue
        if e["tipo"] != "dialogo" and .4 * len(e["narracion"]) < len(nueva) < 1.7 * len(e["narracion"]) and nueva != e["narracion"]:
            print(f"  corregí la escena {c['escena']}: {str(c.get('problema'))[:110]}", flush=True)
            e["narracion"] = nueva


def _enumerar(xs):
    xs = [(x[0].lower() + x[1:] if not x[:2].isupper() else x).rstrip(".") for x in map(str.strip, xs) if x]
    return "; ".join(xs[:-1]) + (" y " if len(xs) > 1 else "") + xs[-1] if xs else "lo que aprendimos hoy"


def _voz(t):
    t = re.sub(r"[*_#`]|\[[^\]]*\]", "", str(t or ""))
    t = re.sub(r"\s*\(([^)]*)\)", r", \1,", t)
    t = limpio(t).replace(",.", ".").replace(",,", ",")
    return re.sub(r",$", "", re.sub(r"\s+([,.;:!?])", r"\1", t).strip())


def _corto(t, n):
    t = _voz(t).strip(" .,:;")
    if len(t) <= n:
        return t
    t = t[:n + 1].rsplit(" ", 1)[0]
    return re.sub(r"(\s+(de|del|la|el|los|las|un|una|y|o|en|con|a|que|para|por))+$", "", t).strip(" ,.;:")


def revisar_escena(e):
    """Deja la escena siempre dibujable, aunque la IA se haya equivocado."""
    if not isinstance(e, dict):
        return None
    e = dict(e)
    e["narracion"] = _voz(e.get("narracion"))
    e["titulo"] = _corto(e.get("titulo", ""), 60 if e.get("tipo") == "portada" else 38)
    els = []
    for x in e.get("elementos") or []:
        if isinstance(x, dict):
            x = {"dibujo": str(x.get("dibujo") or ""), "texto": _corto(x.get("texto"), 48 if e.get("tipo") == "resumen" else 30)}
            if (x["dibujo"] or x["texto"]) and x not in els:
                els.append(x)
    e["elementos"] = els
    e["dialogo"] = [{"quien": l["quien"], "texto": _voz(l["texto"])[:170]} for l in e.get("dialogo") or []
                    if isinstance(l, dict) and l.get("quien") in ("A", "B") and _voz(l.get("texto"))]
    t = e.get("tipo")
    if t not in TIPOS:
        t = "explica"
    if t == "dialogo" and len(e["dialogo"]) < 2:
        t = "explica"
    if t != "dialogo":
        if not e["narracion"]:
            e["narracion"] = " ".join(l["texto"] for l in e["dialogo"])
        e["dialogo"] = []
    if t == "dato":
        e["cifra"] = _voz(e.get("cifra"))
        if not 0 < len(e["cifra"]) <= 24:
            t = "explica"
    if (t == "compara" and len(els) < 2) or (t == "pasos" and len(els) < 2):
        t = "explica"
    e["tipo"] = t
    e["accion"] = e.get("accion") if e.get("accion") in POSES else "explica"
    e["emocion"] = e.get("emocion") if e.get("emocion") in EMOCIONES else "feliz"
    e["fondo"] = e.get("fondo") if e.get("fondo") in FONDOS else "nada"
    try:
        e["personajes"] = max(1, min(3, int(e.get("personajes") or 1)))
    except (TypeError, ValueError):
        e["personajes"] = 1
    if t in ("explica", "resumen") and e["accion"] in ("duerme", "corre", "camina", "sentado", "agachado", "patea"):
        e["accion"] = "explica"
    return e if e["narracion"] or e["dialogo"] else None


def revisar(g):
    g["escenas"] = [e for e in map(revisar_escena, g.get("escenas") or []) if e]
    if len(g["escenas"]) < 3:
        raise RuntimeError("El guion quedó demasiado corto")
    g["titulo"] = _corto(g.get("titulo") or g["escenas"][0]["titulo"], 90)
    g.setdefault("fuentes", [])
    g["etiquetas"] = [limpio(str(x)).lstrip("#") for x in g.get("etiquetas") or []]
    return g
