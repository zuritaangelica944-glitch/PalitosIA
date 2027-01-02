"""Biblioteca de dibujos (OpenMoji, CC BY-SA 4.0): busca por palabra y los traza a mano."""
import json, math, re, zipfile
from functools import lru_cache
from pathlib import Path

import skia
from svgelements import SVG, Shape, Path as SPath, Move, Line, Close, CubicBezier, QuadraticBezier, Arc

from .palabras import _norm, _raiz

RECURSOS = Path(__file__).resolve().parent.parent / "recursos"
_zip = None
VACIAS = {"de", "del", "la", "el", "los", "las", "un", "una", "y", "en", "con", "a", "the", "of", "and", "for",
          "icon", "icono", "dibujo", "emoji", "drawing"}
# palabras frecuentes que el buscador podría interpretar mal
ATAJOS = {
    "tierra": "globe showing Americas", "earth": "globe showing Americas", "planeta": "globe showing Americas",
    "idea": "light bulb", "dinero": "money bag", "money": "money bag", "agua": "droplet", "water": "droplet",
    "cerebro": "brain", "corazon": "red heart", "heart": "red heart", "tiempo": "alarm clock", "time": "alarm clock",
    "reloj": "alarm clock", "clock": "alarm clock", "clima": "sun behind cloud", "weather": "sun behind cloud",
    "casa": "house", "home": "house", "edificio": "office building", "building": "office building",
    "arbol": "deciduous tree", "tree": "deciduous tree", "planta": "seedling", "plant": "seedling",
    "peligro": "warning", "danger": "warning", "cuidado": "warning", "telefono": "mobile phone", "phone": "mobile phone",
    "celular": "mobile phone", "computador": "laptop", "computadora": "laptop", "computer": "laptop",
    "libro": "open book", "book": "open book", "comida": "pot of food", "food": "pot of food",
    "lluvia": "cloud with rain", "rain": "cloud with rain", "nube": "cloud", "viento": "wind face", "wind": "wind face",
    "ciencia": "microscope", "science": "microscope", "quimica": "test tube", "sangre": "drop of blood",
    "blood": "drop of blood", "energia": "high voltage", "energy": "high voltage", "electricidad": "high voltage",
    "electricity": "high voltage", "fuego": "fire", "espacio": "milky way", "space": "milky way",
    "medicina": "pill", "medicine": "pill", "doctor": "stethoscope", "medico": "stethoscope",
    "escuela": "school", "banco": "bank", "ahorro": "money bag", "savings": "money bag", "meta": "bullseye",
    "goal": "bullseye", "ganar": "trophy", "crecimiento": "chart increasing", "growth": "chart increasing",
    "familia": "family", "amigos": "people hugging", "friends": "people hugging", "dormir": "zzz", "sleep": "zzz",
    "sueno": "zzz", "correo": "envelope", "mail": "envelope", "mesa": "chair", "table": "chair", "botiquin": "adhesive bandage",
    "first aid": "adhesive bandage", "linterna": "flashlight", "camara": "camera", "musica": "musical note",
    "sun": "sun", "sol": "sun", "luna": "crescent moon", "moon": "crescent moon", "carro": "automobile",
    "car": "automobile", "auto": "automobile", "coche": "automobile", "bus": "bus", "mapa": "world map",
    "ley": "balance scale", "law": "balance scale", "justicia": "balance scale", "calendario": "calendar",
    "si": "check mark button", "no": "cross mark", "correcto": "check mark button", "incorrecto": "cross mark",
    "error": "cross mark", "pregunta": "red question mark", "question": "red question mark", "leaf": "leaf fluttering in wind",
    "hoja": "leaf fluttering in wind", "oxygen": "bubbles", "oxigeno": "bubbles", "carbon dioxide": "fog",
    "alcancia": "money bag", "piggy bank": "money bag", "billetera": "purse", "wallet": "purse", "contrato": "page facing up",
    "contract": "page facing up", "documento": "page facing up", "escalera": "stairway", "stair": "stairway",
    "gravedad": "red apple", "gravity": "red apple", "atomo": "atom symbol", "atom": "atom symbol",
    "verdura": "leafy green", "vegetable": "leafy green", "vegetal": "leafy green", "fruta": "red apple", "fruit": "red apple",
    "ejercicio": "running shoe", "exercise": "running shoe", "deporte": "soccer ball", "sport": "soccer ball",
    "azucar": "candy", "sugar": "candy", "dinosaurio": "sauropod", "dinosaur": "sauropod", "terremoto": "earthquake",
    "temblor": "earthquake", "sismo": "earthquake", "botella de agua": "plastic bottle", "water bottle": "plastic bottle",
    "botella": "plastic bottle", "bottle": "plastic bottle", "punto de encuentro": "assembly point", "meeting point": "assembly point",
    "mar": "water wave", "oceano": "water wave", "ocean": "water wave", "sea": "water wave", "ola": "water wave",
    "rio": "water wave", "river": "water wave", "trabajo": "briefcase", "job": "briefcase", "work": "briefcase", "empleo": "briefcase",
    "hand washing": "wash hands", "hands washing": "wash hands", "lavarse las mano": "wash hands", "fotosintesis": "seedling",
    "photosynthesis": "seedling", "roma": "classical building", "roman empire": "classical building", "imperio romano": "classical building",
    "gobierno": "classical building", "government": "classical building", "guerra": "crossed swords", "war": "crossed swords",
    "batalla": "crossed swords", "battle": "crossed swords", "porcentaje": "bar chart", "percentage": "bar chart",
    "estadistica": "bar chart", "statistic": "bar chart", "gas": "fuel pump", "contrasena": "key", "password": "key",
    "seguridad": "shield", "security": "shield", "proteccion": "shield", "protection": "shield", "piramide": "great pyramid of giza",
    "pyramid": "great pyramid of giza", "carta": "envelope", "letter": "envelope", "barco": "sailboat", "ship": "sailboat",
    "boat": "sailboat", "nutriente": "red apple", "nutrient": "red apple", "comunicacion": "chats", "communication": "chats",
    "conversacion": "chats", "talk": "chats", "conversation": "chats", "internet": "globe with meridians", "red": "globe with meridians",
    "mundo": "globe with meridians", "world": "globe with meridians", "equipo": "collaboration", "team": "collaboration",
    "estres": "headache", "stress": "headache", "dolor": "headache", "pain": "headache", "calor": "thermometer", "heat": "thermometer",
    "temperatura": "thermometer", "temperature": "thermometer", "frio": "snowflake", "cold": "snowflake", "luz": "light bulb",
    "light": "light bulb", "moneda": "coin", "regla": "clipboard", "rule": "clipboard", "lista": "clipboard", "list": "clipboard",
    "plan": "clipboard", "mundial": "world map", "ciudad": "cityscape", "city": "cityscape", "camino": "motorway", "road": "motorway",
    "accidente": "warning", "accident": "warning", "ayuda": "help others", "help": "help others", "piedra": "rock", "stone": "rock",
    "tierra suelo": "rock", "soil": "rock", "raiz": "seedling", "root": "seedling", "semilla": "beans", "seed": "beans",
    "insecto": "bug", "insect": "bug", "ave": "bird", "pez": "fish", "animal": "paw prints", "basura": "wastebasket", "trash": "wastebasket",
    "reciclar": "recycling symbol", "recycle": "recycling symbol", "contaminacion": "factory", "pollution": "factory",
    "bacteria": "microbe", "virus": "microbe", "germ": "microbe", "celula": "microbe", "cell": "microbe",
}


def _toks(s):
    return frozenset(_raiz(t) for t in _norm(s).split() if t not in VACIAS)


def _abrir():
    global _zip
    if _zip is None:
        _zip = zipfile.ZipFile(RECURSOS / "dibujos.zip")
    return _zip


@lru_cache(None)
def _indice():
    peso = {"people-body": -9, "symbols": -6, "smileys-emotion": -5, "flags": -12, "extras-unicode": -8, "extras-openmoji": -3}
    out = []
    for x in json.loads(_abrir().read("indice.json")):
        nombres = [_toks(n) for n in (x["n"], x["ne"], x["nm"]) if n]
        claves = [_toks(k) for k in x["k"] + x["ke"]]
        out.append((x["h"], peso.get(x["g"], 0), nombres, claves, _norm(x["n"])))
    return out


@lru_cache(None)
def _nombres():
    return {x[4] for x in _indice()}


@lru_cache(None)
def buscar(texto):
    """Devuelve el código del dibujo que mejor representa `texto` (español o inglés), o None."""
    if not texto:
        return None
    n = _norm(texto)
    if n in ATAJOS:
        n = _norm(ATAJOS[n])
    elif n not in _nombres():
        n = _norm(ATAJOS.get(" ".join(_raiz(t) for t in n.split())) or n)
    q = _toks(n)
    if not q:
        return None
    mejor, puntos = None, 0
    for h, peso, nombres, claves, nom in _indice():
        p = 100 if nom == n else 0
        for a in nombres:
            if a == q:
                p = max(p, 90)
            elif q <= a:
                p = max(p, 66 - 5 * len(a - q))
            elif a and a <= q:
                p = max(p, 50 - 6 * len(q - a))
        for c in claves:
            if c == q:
                p = max(p, 60)
            elif q <= c:
                p = max(p, 42 - 3 * len(c - q))
            elif c and c <= q:
                p = max(p, 36 - 6 * len(q - c))
        if p and p + peso > puntos:
            mejor, puntos = h, p + peso
    if puntos >= 22:
        return mejor
    # último intento: la primera palabra que sí tenga dibujo
    partes = [t for t in n.split() if t not in VACIAS and len(t) > 2]
    if len(partes) > 1:
        for t in partes:
            r = buscar(t)
            if r:
                return r
    return None


def recortar(pt, k):
    """Deja visible solo la fracción k del trazo."""
    if k < .9999:
        pt.setPathEffect(skia.TrimPathEffect.Make(0, max(.001, k)))


def _a_skia(sp):
    p = skia.Path()
    for s in sp:
        if isinstance(s, Move):
            p.moveTo(s.end.x, s.end.y)
        elif isinstance(s, Close):
            p.close()
        elif isinstance(s, Line):
            p.lineTo(s.end.x, s.end.y)
        elif isinstance(s, CubicBezier):
            p.cubicTo(s.control1.x, s.control1.y, s.control2.x, s.control2.y, s.end.x, s.end.y)
        elif isinstance(s, QuadraticBezier):
            p.quadTo(s.control.x, s.control.y, s.end.x, s.end.y)
        elif isinstance(s, Arc):
            for c in s.as_cubic_curves():
                p.cubicTo(c.control1.x, c.control1.y, c.control2.x, c.control2.y, c.end.x, c.end.y)
    return p


class Dibujo:
    def __init__(self, h, lado=560):
        self.nombre = next((x[4] for x in _indice() if x[0] == h), "")
        self._mov = None
        self._ruta = self._marco = None
        svg = _abrir().read(h + ".svg").decode()
        # `lado` alto para que se vea nítido incluso en grande
        self.completo = self._raster(svg, lado)
        self.trazos = []
        m = re.search(r'<g id="line"', svg)
        cab = re.search(r"<svg\b[^>]*>", svg).group(0)
        cuerpo = cab + svg[m.start():] if m else svg
        try:
            for e in SVG.parse(__import__("io").StringIO(cuerpo), width=72, height=72).elements():
                if isinstance(e, Shape) and e.stroke is not None and e.stroke.value is not None:
                    p = _a_skia(abs(SPath(e)))
                    largo = 0
                    pm = skia.PathMeasure(p, False)
                    while True:
                        largo += pm.getLength()
                        if not pm.nextContour():
                            break
                    if largo > .1:
                        self.trazos.append((p, largo, float(e.stroke_width or 2)))
        except Exception:
            self.trazos = []
        self.total = sum(t[1] for t in self.trazos) or 1

    @staticmethod
    def _raster(svg, lado):
        cab = re.search(r"<svg\b[^>]*>", svg)
        ns = " ".join(m.group(0) for m in re.finditer(r'xmlns:\w+="[^"]*"', cab.group(0)))
        svg = '<svg viewBox="0 0 72 72" width="%d" height="%d" xmlns="http://www.w3.org/2000/svg" %s>' % (lado, lado, ns) + svg[cab.end():]
        datos = svg.encode()
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(datos, True))
        sup = skia.Surface(lado, lado)
        dom.setContainerSize(skia.Size(lado, lado))
        dom.render(sup.getCanvas())
        return sup.makeImageSnapshot()

    def punta(self, avance):
        """Dónde va la punta del lápiz (en 72 × 72): sigue la línea y luego colorea en zigzag."""
        if self._ruta is None:
            pts = []
            for p, largo, _ in self.trazos:
                pm, hecho = skia.PathMeasure(p, False), 0
                n = max(2, int(largo / self.total * 160))
                lon = pm.getLength()
                for i in range(n):
                    d = largo * i / n - hecho
                    while d > lon and pm.nextContour():
                        hecho, d = hecho + lon, d - lon
                        lon = pm.getLength()
                    q = pm.getPosTan(max(0, min(d, lon)))
                    if q:
                        q = q[0] if isinstance(q, (tuple, list)) else q
                        pts.append((q.x(), q.y()) if hasattr(q, "x") else tuple(q))
            pts = pts or [(20, 20), (52, 20), (52, 52), (20, 52)]
            # los saltos entre un trazo y otro se suavizan: la mano no se teletransporta
            m = len(pts)
            self._ruta = [tuple(sum(v[j] for v in pts[max(0, i - 2):i + 3]) / len(pts[max(0, i - 2):i + 3]) for j in (0, 1)) for i in range(m)]
            self._marco = [f(v[j] for v in pts) for f in (min, max) for j in (0, 1)]
        rt, (x0, y0, x1, y1) = self._ruta, self._marco
        if avance < .66:
            z = avance / .66 * (len(rt) - 1)
            i = min(len(rt) - 2, int(z))
            f = z - i
            return rt[i][0] + (rt[i + 1][0] - rt[i][0]) * f, rt[i][1] + (rt[i + 1][1] - rt[i][1]) * f
        q = min(1, (avance - .66) / .34)
        zx, zy = (x0 + x1) / 2 + (x1 - x0) * .42 * math.cos(q * 6.5 * math.pi), y0 + (y1 - y0) * q
        m = min(1, (avance - .66) / .06)
        return rt[-1][0] + (zx - rt[-1][0]) * m, rt[-1][1] + (zy - rt[-1][1]) * m

    def vivo(self, c, cx, cy, lado, avance, t):
        """Se traza y luego cobra vida con el movimiento propio de lo que es."""
        if self._mov is None:
            from .actuacion import movimiento
            self._mov = movimiento(self.nombre)
        k = max(0, min(1, (avance - 1) * 1.4)) if avance > 1 else 0
        dx, dy, g, sx, sy = self._mov(t)
        c.save()
        c.translate(cx + dx * lado * k, cy + dy * lado * k)
        c.rotate(g * k if abs(g) < 90 else g * (k > 0))
        c.scale(1 + (sx - 1) * k, 1 + (sy - 1) * k)
        self.pintar(c, 0, 0, lado, min(1, avance))
        if 0 < avance < 1.22:
            from .lapiz import lapiz
            x, y = self.punta(avance)
            lapiz.dibuja(c, (x / 72 - .5) * lado, (y / 72 - .5) * lado, avance)
        c.restore()

    def pintar(self, c, cx, cy, lado, avance=1.0, giro=0.0):
        """avance 0..1: primero se traza la línea y luego entra el color."""
        if avance <= 0:
            return
        c.save()
        c.translate(cx, cy)
        c.rotate(giro)
        c.translate(-lado / 2, -lado / 2)
        linea = min(1, avance / .66)
        color = max(0, (avance - .66) / .34)
        if linea < 1 or color < 1:
            c.save()
            c.scale(lado / 72, lado / 72)
            meta = self.total * linea
            for p, largo, w in self.trazos:
                if meta <= 0:
                    break
                pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=0xFF111111,
                                StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
                if meta < largo:
                    recortar(pt, meta / largo)
                c.drawPath(p, pt)
                meta -= largo
            c.restore()
        if color > 0:
            if color < 1:  # el color entra por donde va pasando el lápiz
                self.punta(.5)
                y0, y1 = self._marco[1] / 72 * lado - 4, self._marco[3] / 72 * lado + 6
                y = y0 + (y1 - y0) * color
                b = skia.Path()
                b.moveTo(-9, -9)
                b.lineTo(lado + 9, -9)
                for i in range(13):
                    b.lineTo(lado + 9 - (lado + 18) * i / 12, y + lado * (.035 if i % 2 else -.035))
                b.close()
                c.clipPath(b, True)
            c.drawImageRect(self.completo, skia.Rect.MakeWH(lado, lado), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint())
        c.restore()


@lru_cache(None)
def dibujo(h):
    return Dibujo(h)
