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

from .dibujos import _norm, _raiz, buscar
from .escenas import FONDOS, TIPOS, limpio
from .escenarios import SUCESOS
from .estado import avisar
from .muneco import ACCESORIOS, EMOCIONES, POSES

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
WIKI = os.environ.get("WIKI_URL", "https://es.wikipedia.org/w/api.php")
PARTES = {"reel": 1, "corto": 2, "medio": 4, "largo": 7}   # partes del video, cada una con 3 escenas
POR_PARTE = 3
LETRAS_MINIMAS = 820  # unos 65 segundos de voz antes del resumen
ESCENAS_REEL = 4  # un Reel: 1 a 1 minuto y medio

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
- Tono de documental: sereno, intrigante y cercano. Casi sin signos de exclamación y sin sonar infantil, salvo que las indicaciones lo pidan.
- No te presentes ni saludes en medio del video. No repitas lo ya dicho."""

TIPOS_DESC = """Tipos de escena que puedes usar:
- actua: el personaje VIVE la situación en el lugar. Es la más importante: muestra la historia. Usa "accion", "suceso", "accesorios" y "objeto".
- mal_bien: compara la forma equivocada y la correcta. "accion" es lo que hace mal, "accion_bien" lo que hace bien, y 2 elementos con el letrero de cada una.
- explica: un personaje explica con 2 a 4 dibujos.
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


def _claves(t):
    vacias = {"porque", "como", "para", "cuando", "hacer", "sobre", "despues", "antes", "nuestro", "nuestra", "cosas", "tiene", "funciona", "gente", "entre", "desde", "donde"}
    return {_raiz(p) for p in _norm(t).split() if len(p) > 3 and p not in vacias}


def consultar(tema, busquedas):
    """Artículos de Wikipedia que de verdad traten del tema."""
    textos, fuentes, vistos = [], [], set()
    quiero = _claves(tema + " " + " ".join(busquedas))
    for b in [tema] + busquedas[:4]:
        try:
            q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": b, "srlimit": 3, "format": "json"})
            for hay in _json(f"{WIKI}?{q}")["query"]["search"]:
                titulo = hay["title"]
                # el título debe hablar de algo que se está buscando
                if titulo in vistos or not _claves(titulo) & quiero:
                    continue
                vistos.add(titulo)
                q2 = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "titles": titulo, "format": "json", "redirects": 1})
                pag = next(iter(_json(f"{WIKI}?{q2}")["query"]["pages"].values()))
                tx = re.sub(r"\n+", "\n", re.sub(r"=+ ?(Véase también|Referencias|Bibliografía|Enlaces externos|Notas).*", "", pag.get("extract", ""), flags=re.S)).strip()
                if len(tx) > 200 and "puede referirse a" not in tx[:200]:
                    textos.append(f"[{titulo}]\n{tx[:2400]}")
                    fuentes.append({"titulo": titulo, "url": "https://es.wikipedia.org/wiki/" + urllib.parse.quote(titulo.replace(" ", "_"))})
                    break
        except Exception as e:
            print(f"  no pude consultar «{b}»: {e}", flush=True)
        if len(textos) == 3:
            break
    print("  fuentes: " + (", ".join(f["titulo"] for f in fuentes) or "ninguna"), flush=True)
    return "\n\n".join(textos), fuentes


# ------------------------------------------------------------------ esquemas
_S = {"type": "string"}


def _obj(**p):
    return {"type": "object", "properties": p, "required": list(p)}


def _lista(x, a, b):
    return {"type": "array", "items": x, "minItems": a, "maxItems": b}


GESTOS = [p for p in POSES if not p.startswith("duele_") and p not in ("ausculta", "pone_vacuna", "cae", "trepa", "duerme", "sentado", "escribe", "patea", "levanta_mal", "levanta_bien", "resbala", "quieto")]
_ELEM = _obj(dibujo=_S, texto=_S)
_ESCENA = _obj(tipo={"type": "string", "enum": ["actua", "mal_bien", "explica", "pasos", "compara", "dato", "dialogo"]},
               titulo=_S, narracion=_S, elementos=_lista(_ELEM, 1, 4),
               accion={"type": "string", "enum": list(POSES)}, accion_bien={"type": "string", "enum": list(POSES)}, suceso={"type": "string", "enum": list(SUCESOS)},
               actos=_lista({"type": "string", "enum": GESTOS}, 2, 4),
               accesorios=_lista({"type": "string", "enum": list(ACCESORIOS)}, 0, 3), objeto=_S, decorado=_lista(_S, 3, 4), emocion={"type": "string", "enum": list(EMOCIONES)},
               fondo={"type": "string", "enum": list(FONDOS)}, personajes={"type": "integer", "enum": [1, 2, 3]}, cifra=_S,
               dialogo=_lista(_obj(quien={"type": "string", "enum": ["A", "B"]}, texto=_S), 0, 4))


# ------------------------------------------------------------------ escritura
def _investigar(modelo, tema, pedido):
    """Para temas nuevos: busca en Wikipedia y ordena la explicación antes de escribir."""
    print("· Investigando el tema…", flush=True)
    try:
        b = preguntar(modelo, f"{pedido}\n\nEscribe de 3 a 4 búsquedas cortas (1 a 3 palabras, en español) con los nombres de los artículos de enciclopedia que explican la CAUSA o el concepto central de este tema. Usa términos precisos, por ejemplo «ritmo circadiano» y no «cosas del sueño».",
                      _obj(busquedas=_lista(_S, 3, 4)), .2, 200)["busquedas"]
    except (RuntimeError, KeyError):
        b = [tema]
    datos, fuentes = consultar(tema, b)
    base = f"{pedido}\n\nDATOS DE CONSULTA:\n{datos or '(sin datos: usa solo conocimientos generales y bien establecidos)'}\n\n"

    print("· Entendiendo el tema a fondo…", flush=True)
    exp = preguntar(modelo, base + """Antes de escribir el guion, explica el tema como lo haría un buen profesor.
- respuesta: la respuesta directa y completa en 2 o 3 frases.
- causas: de 3 a 5 ideas o mecanismos concretos que la explican, del más importante al menos, cada uno con su porqué. Solo lo que esté bien establecido.
- ejemplo: una situación cotidiana que lo muestre.
- mito: una creencia equivocada muy común sobre esto, o vacío si no hay una clara.""",
                    _obj(respuesta=_S, causas=_lista(_S, 3, 5), ejemplo=_S, mito=_S), .2, 900)
    base += "EXPLICACIÓN CORRECTA (la columna vertebral del video):\n" + exp["respuesta"] + "\n- " + "\n- ".join(exp["causas"]) + f"\nEjemplo: {exp['ejemplo']}\n" + (f"Mito: {exp['mito']}\n" if exp["mito"].strip() else "") + "\n"
    return base, fuentes


def escribir(tema, duracion="medio", modelo="gemma3:12b", detalles="", ficha=None):
    n = PARTES[duracion]
    por_parte = ESCENAS_REEL if duracion == "reel" else POR_PARTE
    pedido = f"TEMA DEL VIDEO: {tema}" + (f"\nINDICACIONES: {detalles}" if detalles else "")
    if ficha:
        print("· Uso mis datos verificados de este tema.", flush=True)
        fuentes = []
        base = f"{pedido}\n\nDATOS VERIFICADOS (son la columna vertebral del video; úsalos todos los que quepan y NO agregues otras cifras ni afirmaciones):\n- " + "\n- ".join(ficha["hechos"]) + f"\n\nLUGAR SUGERIDO: {ficha['fondo']}. ACCESORIOS: {', '.join(ficha['accesorios']) or 'ninguno'}. SUCESOS SUGERIDOS: {', '.join(ficha['sucesos'])}.\n\n"
    else:
        base, fuentes = _investigar(modelo, tema, pedido)

    print("· Planeando el video…", flush=True)
    avisar("Planeando el video", 14, True, tema=tema)
    plan = preguntar(modelo, base + f"""Planea el video. Devuelve:
- titulo: atractivo y honesto, máximo 45 letras.
- gancho: 2 frases cortas. La primera, de máximo 12 palabras, debe atrapar en 3 segundos; la segunda dice qué se va a descubrir. Nada de «hola» ni «bienvenidos».
- dibujos_portada: 3 palabras en inglés de objetos que representen el tema.
- partes: exactamente {n} partes en orden lógico que respondan de frente a la pregunta del tema (la causa principal, las otras causas, el ejemplo, qué hacer…). Cada una con "titulo" y "puntos" (2 o 3 ideas concretas y correctas). Que no se repitan. Si hay una sola parte, sus puntos son las causas principales.
- resumen: 3 o 4 ideas finales de máximo 6 palabras, cada una con un "dibujo" en inglés.
- despedida: 1 frase que invite a aplicar lo aprendido.
- descripcion: 2 frases para la descripción del video.
- etiquetas: 6 palabras clave.""",
                     _obj(titulo=_S, gancho=_S, dibujos_portada=_lista(_S, 3, 3), partes=_lista(_obj(titulo=_S, puntos=_lista(_S, 2, 3)), n, n),
                          resumen=_lista(_ELEM, 3, 4), despedida=_S, descripcion=_S, etiquetas=_lista(_S, 4, 8)), .5)

    escenas = [{"tipo": "portada", "titulo": plan["titulo"], "narracion": plan["gancho"], "fondo": (ficha or {}).get("fondo", "nada"),
                "elementos": [{"dibujo": d, "texto": ""} for d in plan["dibujos_portada"]], "dialogo": []}]
    indice = "\n".join(f"{i}. {p['titulo']}: {'; '.join(p['puntos'])}" for i, p in enumerate(plan["partes"], 1))
    usados = []
    partes = list(enumerate(plan["partes"], 1))
    while partes:
        i, p = partes.pop(0)
        print(f"· Escribiendo la parte {i} de {n}…", flush=True)
        avisar("Escribiendo el guion", 18 + 30 * min(i, n) // (n + 1), True, titulo=plan["titulo"])
        r = preguntar(modelo, base + f"""PLAN COMPLETO:
{indice}

{TIPOS_DESC}

DIBUJOS DISPONIBLES (usa estos nombres en inglés en "dibujo"; si ninguno sirve, escribe otro objeto concreto en inglés):
{DIBUJOS}

LO ÚLTIMO QUE SE DIJO: {escenas[-1].get('narracion') or 'un diálogo sobre lo anterior'}
TIPOS YA USADOS: {', '.join(usados[-4:]) or 'ninguno'}

Escribe SOLO la parte {i}: «{p['titulo']}». Son exactamente {por_parte} escenas seguidas, de tipos distintos entre sí (al menos una "actua" con suceso o acción clara), que cuenten una pequeña historia y desarrollen: {'; '.join(p['puntos'])}.
En cada escena:
- titulo: máximo 28 letras, con mayúscula solo al inicio.
- narracion: lo que dice la voz, 3 frases (35 a 50 palabras), que continúe con lo anterior y agregue una idea nueva de la EXPLICACIÓN CORRECTA. Cada escena debe enseñar algo; nada de relleno como «es un proceso fascinante».
- narracion: nombra cosas concretas que se puedan dibujar (el objeto, el animal, la máquina), no solo palabras abstractas ni nombres de moléculas difíciles.
- NO repitas frases ni ideas de otra escena.
- elementos: solo objetos VISIBLES que representen LITERALMENTE lo narrado (si hablas de memoria, un cerebro; nunca una casa para decir «fuerte»). Dibujos que muestren justo lo que se narra, en el mismo orden. "texto" es un letrero en español de 1 a 3 palabras que aparezca también en la narración.
- accion y emocion: lo que hace y siente el personaje en ese momento.
- Nunca escribas las palabras «texto» ni «letrero» como contenido.
- fondo: el lugar donde ocurre. altura = andamio alto; obra = construcción; bodega = estantes con cajas.
- actos: el gesto del personaje en CADA frase de la narración, en orden (en "pasos", uno por paso). Debe representar lo que esa frase dice: si dice que llames, telefono; que limpies, limpia; que no lo hagas, niega; que revises, revisa.
  Acciones completas con su escenario: maneja (dentro del carro), cocina, lava (se lava las manos), duerme_cama, abre_ventana, sale (por la puerta), escaleras, medico (en consulta), vacunan (le ponen una vacuna), abraza, come, computador, nada, presenta (gráfica en tablero), nevera.
- suceso: lo que pasa alrededor. caida = se cae de un andamio; caida_frenada = el arnés lo sostiene; objeto_cae = le cae una herramienta; derrame = charco; también fuego, electricidad, idea, dinero, estres, corazon, crecimiento, engranajes, alerta, microbios, mosquitos, sol (quemadura solar), tormenta (rayos), gas (gas tóxico o humo), trafico (carros pasando), salpica (agua hirviendo). Usa "ninguno" si no aplica.
- accesorios: ropa o equipo del personaje en esa escena (vacío si no aplica).
- objeto: en inglés, lo que lleva en la mano, o vacío.
- decorado: 3 o 4 objetos concretos en inglés que ambienten la escena, distintos en cada escena y distintos de "elementos".
- cifra: vacía, salvo en "dato". Ahí va el número o la palabra que la narración dice y explica en esa misma escena, con su unidad (ejemplo: «8 horas»). Nunca inventes un número.
- dialogo: vacío, salvo en "dialogo".""", _obj(escenas=_lista(_ESCENA, por_parte, por_parte)), .6)
        nuevas = []
        for e in (revisar_escena(x) for x in r.get("escenas", [])):
            if e and not any(_repite(e, o) for o in escenas + nuevas):
                nuevas.append(e)
            elif e:
                print(f"  quito una escena repetida: «{e['titulo']}»", flush=True)
        usados += [e["tipo"] for e in nuevas]
        escenas += nuevas
        letras = sum(len(e["narracion"]) + sum(len(l["texto"]) for l in e["dialogo"]) for e in escenas)
        if not partes and letras < LETRAS_MINIMAS and i < n + 4:  # quedó corto: se pide una parte más
            print(f"  el guion va en {letras} letras; agrego otra parte", flush=True)
            partes.append((i + 1, {"titulo": "Consejos prácticos y errores comunes", "puntos": ["un error frecuente y cómo corregirlo", "un consejo fácil de aplicar hoy"]}))
    revisar_datos(modelo, base, escenas)
    try:  # liberar la memoria de la IA antes de dibujar
        _json(f"{OLLAMA}/api/generate", {"model": modelo, "keep_alive": 0}, 60)
    except Exception:
        pass
    if True:
        escenas.append({"tipo": "resumen", "titulo": "Recuerda", "narracion": "Para terminar, recuerda: " + _enumerar([x["texto"] for x in plan["resumen"]]) + ".",
                        "elementos": plan["resumen"], "accion": "senala", "emocion": "feliz", "fondo": "nada"})
    lugares = [e["fondo"] for e in escenas[1:] if e.get("fondo") not in (None, "nada")]
    lugar = ficha["fondo"] if ficha else (max(set(lugares), key=lugares.count) if lugares else "nada")
    escenas.append({"tipo": "cierre", "titulo": "Tenlo presente", "narracion": plan["despedida"], "elementos": [], "fondo": lugar, "accesorios": (ficha or {}).get("accesorios", [])})
    ambientar(escenas, lugar, ficha)
    return revisar({"titulo": plan["titulo"], "descripcion": plan["descripcion"], "etiquetas": plan["etiquetas"], "fuentes": fuentes, "escenas": escenas})


AMBIENTE = {
    "oficina": ["laptop", "pencil", "hot beverage", "clipboard", "calendar", "briefcase", "books", "mobile phone"],
    "fabrica": ["gear", "wrench", "toolbox", "nut and bolt", "battery", "factory", "hammer", "warning"],
    "bodega": ["package", "delivery truck", "clipboard", "label", "shopping cart", "key", "ladder"],
    "obra": ["hammer", "ladder", "brick", "toolbox", "shovel", "screwdriver", "carpentry saw", "wrench"],
    "altura": ["wrench", "toolbox", "link", "hook"],
    "hospital": ["stethoscope", "pill", "syringe", "thermometer", "first aid kit", "adhesive bandage", "red heart"],
    "escuela": ["pencil", "books", "graduation cap", "backpack", "light bulb", "triangular ruler", "memo"],
    "casa": ["teapot", "books", "television", "key", "cat", "candle", "alarm clock"],
    "cocina": ["red apple", "carrot", "bread", "egg", "salt", "spoon", "leafy green"],
    "laboratorio": ["test tube", "dna", "atom symbol", "magnet", "petri dish", "goggles", "light bulb"],
    "calle": ["traffic light", "bicycle", "bus", "stop sign", "shopping bags", "map"],
    "campo": ["sunflower", "butterfly", "bird", "seedling", "honeybee", "deciduous tree"],
    "bano": ["soap", "toothbrush", "roll of paper", "lotion bottle", "sponge", "shower"],
    "piscina": ["sunglasses", "ring buoy", "soccer ball", "tropical drink", "sun", "thong sandal"],
    "noche": ["star", "crescent moon", "zzz", "owl", "candle", "bed"],
    "nada": ["light bulb", "star", "books", "puzzle piece", "pencil", "red question mark"]}


def ambientar(escenas, lugar, ficha=None):
    """Completa lo que la IA deje vacío, para que ninguna escena quede pelada ni fuera de contexto."""
    usados, turno = [], 0
    equipo = (ficha or {}).get("accesorios", [])
    sucesos = [s for s in (ficha or {}).get("sucesos", []) if s != "ninguno"]
    puestos = {e.get("suceso") for e in escenas}
    for e in escenas:
        if ficha:  # con ficha, el lugar, el equipo y los sucesos salen de ella: nada fuera de contexto
            e["fondo"], e["accesorios"], e["decorado"] = lugar, list(equipo), []
            if e.get("suceso") not in sucesos:
                e["suceso"] = "ninguno"
            if e["tipo"] == "compara":
                e["tipo"] = "explica"
            if e.get("accion") in ("resbala", "cae", "trepa", "levanta_mal", "patea", "duerme", "carga") and e["tipo"] == "actua" and ficha["categoria"] != "riesgos":
                e["accion"] = "explica"
        if e.get("fondo") in (None, "", "nada"):
            e["fondo"] = lugar
        e["decorado"] = []  # los dibujos salen de lo que se nombra, no de un relleno
        if equipo and not e.get("accesorios") and e["tipo"] != "mal_bien":
            e["accesorios"] = equipo
        if e["tipo"] == "mal_bien" and equipo:
            e["accesorios"] = equipo
        if e["tipo"] == "actua" and e.get("suceso") in (None, "", "ninguno"):
            nuevo = next((s for s in sucesos if s not in puestos), None)
            if nuevo:
                e["suceso"] = nuevo
                puestos.add(nuevo)
    # que siempre haya al menos una escena vivida
    if sucesos and not any(e["tipo"] == "actua" for e in escenas):
        e = next((e for e in escenas[1:] if e["tipo"] == "explica"), None)
        if e:
            e.update(tipo="actua", suceso=sucesos[0], elementos=e["elementos"][:2])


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


def _repite(a, b):
    x, y = (set(_norm(e["narracion"]).split()) for e in (a, b))
    x, y = ({p for p in s if len(p) > 3} for s in (x, y))
    return len(x) > 6 and len(x & y) / max(1, min(len(x), len(y))) > .62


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


def _letras(n):
    """Número entero en palabras (hasta 999 999)."""
    u = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte".split()
    d = "x x veinti treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()
    c = "x ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split()
    if n <= 20:
        return u[n]
    if n < 30:
        return "veinti" + u[n - 20]
    if n < 100:
        return d[n // 10] + (" y " + u[n % 10] if n % 10 else "")
    if n < 1000:
        return "cien" if n == 100 else c[n // 100] + (" " + _letras(n % 100) if n % 100 else "")
    return ("mil" if n // 1000 == 1 else _letras(n // 1000) + " mil") + (" " + _letras(n % 1000) if n % 1000 else "")


def _cifra_dicha(cifra, narracion):
    """La cifra en pantalla tiene que decirse en la narración: así nunca aparece un número suelto."""
    nar = _norm(narracion)
    m = re.search(r"\d[\d .]*(?:,\d+)?", cifra)
    if not m:
        ps = _claves(cifra)
        return not ps or bool(ps & _claves(narracion))
    crudo = m.group(0).strip(" .")
    entero = re.sub(r"\D", "", crudo.split(",")[0])
    if re.search(rf"(?<!\d){entero}(?!\d)", re.sub(r"(?<=\d)[ .](?=\d{{3}})", "", narracion)):
        return True
    if len(entero) > 6:
        return False
    dicho = _letras(int(entero))
    return bool(re.search(rf"\b{re.escape(dicho)}\b", nar) or (dicho.endswith("uno") and re.search(rf"\b{dicho[:-1]}\b", nar)))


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
            if str(x.get("texto")).strip().lower() in ("texto", "letrero", "dibujo"):
                x["texto"] = ""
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
        if not 0 < len(e["cifra"]) <= 24 or not _cifra_dicha(e["cifra"], e["narracion"]):
            t = "explica"
    if (t in ("compara", "mal_bien") and len(els) < 2) or (t == "pasos" and len(els) < 2):
        t = "explica"
    e["tipo"] = t
    e["accion"] = e.get("accion") if e.get("accion") in POSES else "explica"
    e["emocion"] = e.get("emocion") if e.get("emocion") in EMOCIONES else "feliz"
    e["accion_bien"] = e.get("accion_bien") if e.get("accion_bien") in POSES else "celebra"
    e["suceso"] = e.get("suceso") if e.get("suceso") in SUCESOS else "ninguno"
    e["accesorios"] = [a for a in dict.fromkeys(e.get("accesorios") or []) if a in ACCESORIOS]
    e["actos"] = [a for a in e.get("actos") or [] if a in POSES][:5]
    e["decorado"] = [str(x) for x in e.get("decorado") or []][:4]
    ps = e["titulo"].split()
    if len(ps) > 2 and sum(p[:1].isupper() for p in ps) > len(ps) * .6 and not e["titulo"].isupper():  # Título Así -> Título así
        e["titulo"] = " ".join([ps[0]] + [p if p.isupper() and len(p) > 1 else p[:1].lower() + p[1:] for p in ps[1:]])
    e["titulo"] = e["titulo"][:1].upper() + e["titulo"][1:]
    if t == "mal_bien" and e["accion"] == e["accion_bien"]:
        e["accion"], e["accion_bien"] = "duda", "celebra"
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
