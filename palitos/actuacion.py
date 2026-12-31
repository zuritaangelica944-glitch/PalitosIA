"""Qué hace el muñeco según lo que se dice, y cómo se mueve cada dibujo según lo que es."""
import math
import re

from .dibujos import _norm

s = math.sin

# (palabras de la narración, pose, emoción). Gana la primera que coincida; se busca por raíz.
ACTOS = [
    (r"llam\w*|telefon\w*|emergencias", "telefono", "serio"),
    (r"limpi\w*|barr\w*|derram\w*|orden\w*", "limpia", "feliz"),
    (r"lav\w*|frot\w*|jabon|unas|pulgares", "frota", "feliz"),
    (r"respir\w*|calma", "respira", "feliz"),
    (r"agach\w*|humo", "agachado", "preocupado"),
    (r"(?:mir|revis|comprob|comprueb|busc|observ|descubr)\w*|grietas", "revisa", "serio"),
    (r"escuch\w*|oye\w*|ruido|oido\w*", "escucha", "serio"),
    (r"anot\w*|escrib\w*|agend\w*|registr\w*|lista", "anota", "feliz"),
    (r"estudi\w*|repas\w*|libro|lee\w*|aprend\w*|examen", "lee", "serio"),
    (r"repar\w*|martill\w*|constru\w*", "martilla", "feliz"),
    (r"bebe\w*|sed|hidrat\w*", "bebe", "feliz"),
    (r"calor|sud\w*|sol", "suda", "preocupado"),
    (r"dolor|duel\w*|tiron|lesion\w*|lastim\w*|golpe\w*|fractur\w*", "duele", "triste"),
    (r"levantate|muev\w*|muevete|estir\w*|musculos|cuello|hombros", "estira", "feliz"),
    (r"corr\w*|afan|prisa|persigui\w*", "corre", "preocupado"),
    (r"cansad\w*|sueno|duerm\w*|dorm\w*|agotad\w*", "bosteza", "triste"),
    (r"nunca|jamas|prohibid\w*", "niega", "serio"),
    (r"no", "niega", "serio"),
    (r"miedo|peligro\w*|alarma|fuego|atrap\w*|furios\w*|susto", "asustado", "sorpresa"),
    (r"empuj\w*|carretilla|carg\w*|peso|pesa", "empuja", "serio"),
    (r"agarra|sujet\w*|enganch\w*|ajust\w*|bloque\w*|desconect\w*|cambia|guarda|guardalo", "manipula", "feliz"),
    (r"pide|pida|pedir|ayuda|avis\w*|report\w*|senaliz\w*", "pide_ayuda", "preocupado"),
    (r"piens\w*|pensar|record\w*|memoria|cerebro|preguntas?|sabes|por que", "piensa", "serio"),
    (r"habl\w*|explic\w*|repit\w*|confirm\w*|disculp\w*|negoci\w*|dile|dilo", "conversa", "feliz"),
    (r"ganancia|dinero|paga\w*|ventas|cobr\w*|caja|ahorr\w*|intereses", "cuenta_dinero", "feliz"),
    (r"camin\w*|sal|sales|escaleras|avanz\w*", "camina", "feliz"),
    (r"mejor|bien|logr\w*|celebr\w*|crec\w*|funciona|gracias|agradece|salva\w*|listo", "celebra", "feliz"),
    (r"corazon|cuid\w*|casa|familia|vida", "corazon", "feliz"),
    (r"arriba|cielo|cae\w*|encima", "senala_arriba", "serio"),
]
_ACTOS = [(re.compile(rf"^(?:{r})$"), p, e) for r, p, e in ACTOS]

# lo que lleva en la mano en cada pose: (dibujo, tamaño, dx, dy, giro)
EN_MANO = {"telefono": ("mobile phone", 15, 1, -3, 12), "limpia": ("broom", 46, 5, 9, -12), "revisa": ("magnifying glass tilted left", 26, 4, -7, 0),
           "anota": ("clipboard", 24, 2, -4, -8), "lee": ("open book", 30, -1, -5, 0), "martilla": ("hammer", 27, 2, -8, 20),
           "bebe": ("plastic bottle", 22, -3, -5, -58), "cuenta_dinero": ("dollar banknote", 24, 2, -4, 0), "corazon": ("red heart", 22, -1, -7, 0), "frota": ("bubbles", 17, 1, -7, 0),
           "manipula": ("wrench", 21, 3, -4, 0)}


def acto_de(palabra):
    for r, p, e in _ACTOS:
        if r.match(palabra):
            return p, e
    return None


def por_frases(actos, frases, inicio):
    """Un gesto elegido para cada frase."""
    from .muneco import EMOCION_DE
    emo = {p: e for _, p, e in ACTOS}
    g = [inicio]
    for a, f in zip(actos, frases):
        g.append((max(0, f[0] - .12), a, emo.get(a) or EMOCION_DE.get(a, "feliz")))
    return g


def actuar(palabras, inicio, base, minimo=1.5):
    """palabras: [(t, palabra)]. Devuelve [(t, pose, emoción)] sincronizado con la voz."""
    out = [inicio]
    for t, p in palabras:
        a = acto_de(p)
        if not a or a[0] == out[-1][1]:
            continue
        flojo = p == "no" or a[0] in ("celebra", "camina", "piensa")  # gestos genéricos: solo si no hay otro reciente
        if t - out[-1][0] < (minimo * 1.5 if flojo else minimo):
            continue
        out.append((max(0, t - .18), *a))
    # tras cada gesto, vuelve a explicar si hay silencio largo
    final = []
    for i, g in enumerate(out):
        final.append(g)
        sig = out[i + 1][0] if i + 1 < len(out) else 1e9
        if i and sig - g[0] > 3.4:
            final.append((g[0] + 2.8, base if base not in ("quieto",) else "explica", "feliz"))
    return final


# ------------------------------------------------------------------ movimiento de los dibujos
def _late(t):
    k = (t * 1.25) % 1
    z = 1 + .16 * math.exp(-((k - .1) / .06) ** 2) + .10 * math.exp(-((k - .3) / .07) ** 2)
    return 0, 0, 0, z, z


def _vibra(t):
    on = (t % 1.7) < .9
    return (.02 * s(t * 60) if on else 0), 0, (11 * s(t * 46) if on else 0), 1, 1


def _gira(t):
    return 0, 0, t * 55, 1, 1


def _arde(t):
    return .012 * s(t * 17), 0, 3.5 * s(t * 11), 1 + .05 * s(t * 19), 1 + .10 * s(t * 13)


def _gotea(t):
    k = (t * .75) % 1
    return 0, -.10 + .26 * k * k, 0, 1 - .12 * s(k * 3.14), 1 + .14 * s(k * 3.14)


def _campana(t):
    return 0, 0, 20 * s(t * 7.5) * (.45 + .55 * abs(s(t * .9))), 1, 1


def _rueda(t):
    return .10 * s(t * 1.5), -.012 * abs(s(t * 15)), 1.6 * s(t * 15), 1, 1


def _vuela(t):
    return .05 * s(t * 1.3), -.10 * (.5 + .5 * s(t * 1.7)), 5 * s(t * 1.3), 1, 1


def _moneda(t):
    return 0, -.03 * abs(s(t * 2.4)), 0, max(.12, abs(math.cos(t * 2.4))), 1


def _llave(t):
    k = (t * .5) % 1
    return 0, 0, 65 * (s(min(1, k * 2.2) * 3.14) if k < .46 else 0), 1, 1


def _alerta(t):
    z = 1 + .09 * abs(s(t * 4.5))
    return 0, 0, 2 * s(t * 9), z, z


def _bicho(t):
    return .05 * s(t * 2.3), .05 * s(t * 3.1 + 1), 24 * s(t * 1.2), 1 + .05 * s(t * 5), 1 - .05 * s(t * 5)


def _rayo(t):
    z = 1 + (.12 if int(t * 9) % 4 == 0 else 0)
    return .02 * s(t * 37), 0, 0, z, z


def _golpea(t):
    k = (t * 1.3) % 1
    return 0, 0, (-34 * k / .7 if k < .7 else -34 + 60 * (k - .7) / .3), 1, 1


def _barre(t):
    return .09 * s(t * 4), 0, 13 * s(t * 4), 1, 1


def _paso(t):
    return .06 * s(t * 5), -.07 * max(0, s(t * 5 + 1.2)), 13 * s(t * 5), 1, 1


def _orbita(t):
    return .08 * s(t * 2), .06 * math.cos(t * 2), 5 * s(t * 2), 1, 1


def _escribe(t):
    return .06 * s(t * 1.5) + .012 * s(t * 24), .014 * s(t * 21), 6 * s(t * 12), 1, 1


def _salta(t):
    k = (t * .8) % 1
    y = -.18 * s(min(1, k / .55) * 3.14) if k < .55 else 0
    ap = .10 * math.exp(-((k - .58) / .05) ** 2)
    return 0, y, 0, 1 + ap, 1 - ap


def _piensa(t):
    z = 1 + .045 * s(t * 3.2)
    return 0, 0, 2.5 * s(t * 1.6), z, 1 + .045 * s(t * 3.2 + 1)


def _parpadea(t):
    return .03 * s(t * 1.3), 0, 0, 1, (.12 if (t % 2.3) < .14 else 1)


def _flota(t):
    return .03 * s(t * 1.4), -.05 * s(t * 2), 6 * s(t * 1.2), 1 + .06 * s(t * 2), 1 + .06 * s(t * 2)


def _hoja(t):
    k = (t * .6) % 1
    return 0, 0, 0, 1, 1 - (.30 * s(k / .3 * 3.14) if k < .3 else 0)


def _saluda(t):
    return 0, 0, 15 * s(t * 6), 1, 1


def _crece(t):
    k = (t * .45) % 1
    z = 1 + .10 * s(min(1, k * 2) * 3.14)
    return 0, -.04 * s(min(1, k * 2) * 3.14), 0, z, z


def _suave(t):
    return 0, .012 * s(t * 1.8), 2 * s(t * 1.3), 1, 1


MOV = [
    (r"heart", _late), (r"alarm clock|stopwatch|telephone|mobile phone|pager|vibration", _vibra), (r"gear|wheel|clockwise|atom|fan|compass", _gira),
    (r"fire$|candle|volcano", _arde), (r"drop|water wave|soap|syringe|bottle", _gotea), (r"bell|umbrella|ribbon|mirror ball", _campana),
    (r"ambulance|automobile|bus|truck|taxi|car|motorcycle|bicycle|train|cart|engine$", _rueda), (r"airplane|bird|butterfly|rocket|dove|balloon|bee|satellite|envelope|kite", _vuela),
    (r"coin|banknote|medal|money with", _moneda), (r"key|locked", _llave), (r"warning|no entry|stop sign|cross mark|exclamation|question|prohibited|enraged", _alerta),
    (r"microbe|dna|spider|bug|ant$|worm", _bicho), (r"high voltage|lightning|battery|plug|wireless", _rayo), (r"hammer|axe|pick", _golpea), (r"broom|sponge|toothbrush|wash hands", _barre),
    (r"shoe|boot|stairway|exit|footprint", _paso), (r"magnifying|microscope|telescope|flashlight|camera", _orbita), (r"pencil|pen$|memo|crayon|paintbrush", _escribe),
    (r"package|money bag|ball|elevator|assembly|backpack|briefcase", _salta), (r"brain|stomach|lungs|liver|intestine|light bulb|bone|backache|headache", _piensa), (r"eye|glasses", _parpadea),
    (r"zzz|cloud|fog|wind|foggy|hot beverage|bubbles|snow|star|moon", _flota), (r"calendar|book|page|clipboard|receipt|newspaper", _hoja), (r"hand|fist|handshake|gloves|hugging|speaking|chats|loudspeaker|megaphone|ear$|smiling|performing", _saluda),
    (r"chart|seedling|tree|sunflower|trophy|check|shield|bullseye|sun", _crece)]
_MOV = [(re.compile(r), f) for r, f in MOV]


def movimiento(nombre):
    n = _norm(nombre or "")
    return next((f for r, f in _MOV if r.search(n)), _suave)
