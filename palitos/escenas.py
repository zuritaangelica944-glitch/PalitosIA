"""Convierte cada escena del guion en dibujo animado."""
import math
import re
from functools import lru_cache

import skia

from .actuacion import acto_de, actuar, por_frases
from .dibujos import RECURSOS, buscar, dibujo, recortar, _norm, _raiz
from .escenarios import LUGARES, SUCESOS, ico, pintar_lugar, suceso, suceso_altura
from .contexto import LEXICO, exacto
from .escenarios import tema_de_fondo
from .lapiz import lapiz
from .nombrados import de_mano, nombrado
from .utileria import UTILERIA, accion_de, actuar_con, donde_duele, despedir
from .muneco import EMOCION_DE, Muneco, TINTA, _pinta, suave

PAPEL = 0xFFFDFCF7
ACENTOS = [0xFFFFD24D, 0xFF8FD3F7, 0xFFFFA48F, 0xFFA5DE9B, 0xFFD3B5F2]
GRIS = 0xFFD9D6CC
TRAZA = 1.25  # segundos que tarda el lápiz en un dibujo


@lru_cache(None)
def _tipo(nombre):
    return skia.Typeface.MakeFromFile(str(RECURSOS / nombre))


@lru_cache(None)
def fuente(tam, titulo=False):
    f = skia.Font(_tipo("GochiHand.ttf" if titulo else "PatrickHand.ttf"), tam)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def limpio(t):
    f = _tipo("PatrickHand.ttf")
    t = t.replace("→", "-").replace("₂", "2").replace("₃", "3").replace("\n", " ")
    return re.sub(r"\s+", " ", "".join(c for c in t if c == " " or f.unicharToGlyph(ord(c)))).strip()


def partir(texto, f, ancho):
    lineas, act = [], ""
    for p in texto.split():
        q = (act + " " + p).strip()
        if act and f.measureText(q) > ancho:
            lineas.append(act)
            act = p
        else:
            act = q
    return lineas + ([act] if act else [])


@lru_cache(4096)
def encajar(texto, ancho, max_lineas, tam, titulo=False, minimo=26):
    while True:
        f = fuente(tam, titulo)
        ls = partir(texto, f, ancho)
        if tam <= minimo or (len(ls) <= max_lineas and all(f.measureText(l) <= ancho for l in ls)):
            return ls, tam
        tam -= 2


def texto(c, t, cx, y, ancho, lineas, tam, color=TINTA, titulo=False, alfa=1.0, izq=False, centrar_v=False):
    """y = parte de arriba (o el centro si centrar_v). Devuelve el alto usado."""
    ls, tam = encajar(limpio(t), ancho, lineas, tam, titulo)
    f = fuente(tam, titulo)
    alto = tam * 1.12
    if centrar_v:
        y -= alto * len(ls) / 2
    p = skia.Paint(AntiAlias=True, Color=color, Alphaf=alfa)
    for i, l in enumerate(ls):
        x = cx if izq else cx - f.measureText(l) / 2
        c.drawString(l, x, y + tam * .86 + i * alto, f, p)
    return alto * len(ls)


def rebote(x):
    x = max(0, min(1, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def trazo(c, pts, avance, ancho=6, color=TINTA, curva=False):
    p = skia.Path()
    p.moveTo(*pts[0])
    if curva:
        p.quadTo(*pts[1], *pts[2])
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    pt = _pinta(ancho, color)
    if avance <= 0:
        return
    recortar(pt, avance)
    c.drawPath(p, pt)


def flecha(c, a, b, avance, color=TINTA):
    trazo(c, [a, ((a[0] + b[0]) / 2 - (b[1] - a[1]) * .12, (a[1] + b[1]) / 2 - abs(b[0] - a[0]) * .16), b], avance * 1.25, 6, color, True)
    if avance > .8:
        an = math.atan2(b[1] - a[1], b[0] - a[0]) + .3 * (1 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 0)
        for d in (2.55, -2.55):
            trazo(c, [b, (b[0] + 24 * math.cos(an + d), b[1] + 24 * math.sin(an + d))], 1, 6, color)


def caja(c, r, color=0xFFFFFFFF, borde=TINTA, ancho=5, radio=26):
    rr = skia.RRect.MakeRectXY(r, radio, radio)
    c.drawRRect(rr, _pinta(1, color, True))
    if ancho:
        c.drawRRect(rr, _pinta(ancho, borde))


# ------------------------------------------------------------------ escena base
class Escena:
    """d: datos de la escena; frases: [(t0, t1, quien, texto, envolvente)] en tiempo local."""

    def __init__(self, d, frases, dur, W, H, num, fps):
        self.d, self.frases, self.dur, self.W, self.H, self.num, self.fps = d, frases, dur, W, H, num, fps
        self.v = H > W
        self._nombra = None
        self.acento = ACENTOS[num % len(ACENTOS)]
        self.titulo = limpio(d.get("titulo", ""))
        self.arriba = 330 if self.v else 190
        self.suelo = 1400 if self.v else 890
        self.elem = []
        for e in d.get("elementos", []):
            tx = limpio(e.get("texto", ""))
            h = exacto(e.get("dibujo", "")) or buscar(e.get("dibujo", "")) or exacto(tx)
            if h or tx:
                self.elem.append(dict(texto=tx, dib=dibujo(h) if h else None, clave=e.get("dibujo", "")))
        self._tiempos()
        self.efectos = []  # (t, tipo, dur) para el audio
        self.preparar()

    def objeto(self):
        h = buscar(self.d.get("objeto") or "")
        return dibujo(h) if h else None

    def palabras(self):
        out = []
        for t0, t1, _, tx, _ in self.frases:
            ps = re.findall(r"\w+", _norm(tx))
            pos = [m.start() for m in re.finditer(r"\w+", _norm(tx))]
            largo = max(1, len(_norm(tx)))
            out += [(t0 + (t1 - t0) * a / largo, p) for p, a in zip(ps, pos)]
        return out

    def actuacion(self, inicio, base):
        actos = list(self.d.get("actos") or [])
        g = por_frases(actos, self.frases, inicio) if actos else actuar(self.palabras(), inicio, base, 1.7)
        if self.d.get("suceso") in (None, "", "ninguno", "alerta", "idea", "corazon", "estres", "microbios", "trafico"):
            for f in self.frases:  # si la frase describe una acción completa, esa manda
                a = accion_de(f[3]) if f[2] == "N" else None
                if a:
                    g = [x for x in g if not f[0] - .3 <= x[0] < f[1]] + [(max(0, f[0] - .12), a, "serio" if a in ("maneja", "sale", "medico") else "feliz")]
                    sig = next((x for x in self.frases if x[0] >= f[1]), None)
                    if sig and not any(sig[0] - .3 <= x[0] < sig[1] for x in g) and not accion_de(sig[3]):
                        g.append((sig[0] - .12, "explica", "feliz"))
        todo = self.d.get("titulo", "") + " " + self.d.get("narracion", "")
        for i, x in enumerate(g):
            if x[1] == "duele":
                f = next((f for f in self.frases if f[0] - .35 <= x[0] < f[1]), None)
                g[i] = (x[0], donde_duele(f[3] if f else "", todo), *x[2:])
        return sorted(g, key=lambda x: x[0])

    def mirar(self, t):
        """Los ojos viajan al dibujo que acaba de aparecer y luego vuelven."""
        x = y = 0.0
        for e in self.elem:
            k = t - e["t"]
            if 0 <= k < 2.2 and "xy" in e:
                dx, dy = e["xy"][0] - self.W * (.5 if self.v else .17), e["xy"][1] - (self.suelo - 350)
                d = math.hypot(dx, dy) or 1
                p = suave(k / .22) * suave((2.2 - k) / .35)
                x, y = x * (1 - p) + 2.1 * dx / d * p, y * (1 - p) + 1.8 * dy / d * p
        return x, y

    # --- cuándo aparece cada elemento: al nombrarlo, o repartidos
    def _tiempos(self):
        n = len(self.elem)
        if not n:
            return
        fin = max((f[1] for f in self.frases), default=self.dur)
        palabras = []
        for t0, t1, _, tx, _ in self.frases:
            ps = re.findall(r"\w+", _norm(tx))
            for i, p in enumerate(ps):
                palabras.append((t0 + (t1 - t0) * i / max(1, len(ps)), _raiz(p)))
        previo = .15
        for i, e in enumerate(self.elem):
            justo = .25 + (fin - 1.2) * i / n
            claves = {_raiz(p) for p in _norm(e["texto"]).split() if len(p) > 3}
            t = next((t for t, p in palabras if p in claves and t >= previo), None)
            e["t"] = max(previo, min(t - .35, justo + fin * .28) if t is not None else justo)
            previo = e["t"] + (TRAZA * .85 if e["dib"] else .55)
        # que el último alcance a verse
        tope = max(.3, self.dur - 1.8)
        if self.elem[-1]["t"] > tope:
            k = tope / self.elem[-1]["t"]
            for e in self.elem:
                e["t"] *= k

    def preparar(self):
        self.sonar_elementos()
        self.acc = set(self.d.get("accesorios") or [])
        self.prota = Muneco(self.guion_prota(), self.d.get("estilo", 0), self.num * .7, self.acc)
        self.prota.mirada = self.mirar
        self.prota.en_mano = self.en_mano

    def sonar_elementos(self):
        for e in self.elem:
            self.efectos.append((e["t"], "lapiz" if e["dib"] else "pop", 1.0))

    def guion_prota(self, senalar=False):
        """El muñeco actúa lo que dice la voz."""
        base = self.d.get("accion", "explica")
        emo = self.d.get("emocion") or EMOCION_DE.get(base, "feliz")
        g = self.actuacion((0, base, emo), base)
        if senalar:  # en los huecos, señala el dibujo que aparece
            for e in self.elem:
                if all(abs(e["t"] - x[0]) > 1.3 for x in g):
                    g.append((e["t"], "senala", emo))
        return sorted(g, key=lambda x: x[0])

    def boca(self, t, quien=None):
        for t0, t1, q, _, env in self.frases:
            if t0 <= t < t1 and (quien is None or q == quien):
                i = int((t - t0) * self.fps)
                if i < len(env):
                    return float(env[i]) * (.74 + .26 * math.sin(t * 21))
        return 0.0

    # --- fondo
    def fondo(self, c, t):
        n = int(self.d.get("toma") or 0)
        c.save()
        if n % 2:  # la segunda vez, el lugar se ve desde el otro lado
            c.translate(self.W, 0)
            c.scale(-1, 1)
        if n % 4 >= 2:  # y luego, más de cerca
            c.translate(self.W * .5, self.suelo)
            c.scale(1.28, 1.28)
            c.translate(-self.W * .62, -self.suelo)
        if self.lugar() == "tema":
            c.restore()
            c.save()
            tema_de_fondo(c, self.d.get("ambiente") or [], self.W, self.H, self.suelo, self.num, n, t)
        else:
            pintar_lugar(c, self.lugar(), self.W, self.H, self.suelo, self.arriba, t)
        c.restore()
        S, W = self.suelo, self.W
        if self.lugar() != "altura":
            p = skia.Path()
            p.moveTo(0, S)
            for i in range(1, 13):
                p.quadTo(W * (i - .5) / 12, S + (4 if i % 2 else -3), W * i / 12, S)
            c.drawPath(p, _pinta(5, 0xFF6F6B62))

    def lugar(self):
        return self.d.get("fondo") or "nada"

    def nombrar(self):
        """[(t, dibujo)]: lo que la voz nombra y todavía no está en pantalla, en el momento en que lo dice."""
        if self._nombra is None:
            ya = {e["dib"].nombre for e in self.elem if e["dib"]}
            out = []
            for t, p in self.palabras():
                n = nombrado(p, self.lugar()) or (LEXICO.get(p) if p not in ("sal", "te", "cuenta", "cuentas", "caja", "cajas") else None)
                h = (exacto(n) or buscar(n)) if n else None
                if h and dibujo(h).nombre not in ya:
                    ya.add(dibujo(h).nombre)
                    out.append((max(.2, t - .25), dibujo(h)))
            # un solo lápiz: cada dibujo espera a que termine el anterior
            fijos = [e["t"] for e in self.elem if e["dib"]]
            self._nombra, libre = [], .2
            for t, d in out:
                t = max(t, libre)
                for f in fijos:
                    if f - TRAZA * .8 < t < f + TRAZA * .8:
                        t = f + TRAZA * .8
                if t < self.dur - 1.4:
                    self._nombra.append((t, d))
                    libre = t + TRAZA * .8
        return self._nombra

    def adornos(self, c, t, puntos):
        """Cada cosa que se nombra aparece al lado del muñeco; si se acaban los puestos, reemplaza a la más vieja."""
        if not puntos:
            return
        vivos = {}
        for i, (t0, d) in enumerate(self.nombrar()):
            if t >= t0:
                vivos[i % len(puntos)] = (t0, d)
        for i, (t0, d) in vivos.items():
            x, y, lado = puntos[i]
            k = t - t0
            z = rebote(k / .4)
            c.drawCircle(x, y, lado * .62 * z, _pinta(1, 0xFFFFFFFF, True))
            c.drawCircle(x, y, lado * .62 * z, _pinta(3.5, 0xFF8A857A))
            d.vivo(c, x, y, lado * .86, k / TRAZA, k)

    def en_mano(self, pose, t, normal):
        """Lo que sostiene depende de la escena."""
        if pose == "manipula":
            cerca = [e for e in self.elem if e["dib"] and e["t"] - .5 <= t and de_mano(e["dib"].nombre)]
            if cerca:
                return cerca[-1]["dib"].nombre
            return "wrench" if self.lugar() in ("fabrica", "obra", "altura") else None
        if pose == "limpia":
            dice = _norm(" ".join(f[3] for f in self.frases if f[0] - .3 <= t <= f[1] + .3))
            return "broom" if re.search(r"piso|derram|barr|trape|patio|pasillo|camino|tapete|limpieza", dice) or self.lugar() in ("fabrica", "bodega", "calle", "obra") else "sponge"
        return normal

    def pintar_prota(self, c, x, alto, t, objeto=None, m=None):
        """El muñeco, con lo que necesite para la acción que está haciendo."""
        m = m or self.prota
        g = m.guion
        i = max([j for j, q in enumerate(g) if q[0] <= t], default=0)
        if g[i][1] in UTILERIA:
            actuar_con(c, m, g[i][1], x, self.suelo, alto, t, t - g[i][0], self.boca(t), self.W)
        elif i and g[i - 1][1] in UTILERIA and t - g[i][0] < .35:
            despedir(c, m, g[i - 1][1], x, self.suelo, alto, t, t - g[i][0], self.boca(t), self.W, objeto)
        else:
            m.pintar(c, x, self.suelo, alto, t, self.boca(t), objeto=objeto)

    def haciendo_ahora(self, t):
        g = self.prota.guion
        return g[max([j for j, q in enumerate(g) if q[0] <= t], default=0)][1]

    def ocupado(self, t):
        g = self.prota.guion
        i = max([j for j, q in enumerate(g) if q[0] <= t], default=0)
        return g[i][1] in UTILERIA

    def pintar_titulo(self, c, t):
        if not self.titulo:
            return
        W = self.W
        ancho = W * (.88 if self.v else .84)
        y = 150 if self.v else 52
        ls, tam = encajar(self.titulo, ancho, 2 if self.v else 1, 88 if self.v else 84, True)
        f = fuente(tam, True)
        a = suave(t / .95)
        am = max(f.measureText(l) for l in ls) + 70
        caja(c, skia.Rect.MakeXYWH(W / 2 - am / 2, y - 12, am, len(ls) * tam * 1.05 + 30), 0xEEFFFFFF, 0, 0, 30)
        for i, l in enumerate(ls):
            an = f.measureText(l)
            base = y + tam * .86 + i * tam * 1.05
            # marcador de color detrás
            trazo(c, [(W / 2 - an / 2 - 8, base - tam * .14), (W / 2 + an / 2 + 8, base - tam * .20)], suave((t - .7) / .5), tam * .42, self.acento)
            c.save()
            al = max(0, min(1, a * len(ls) - i))
            c.clipRect(skia.Rect.MakeLTRB(0, 0, W / 2 - an / 2 + (an + 20) * al, self.H))
            if 0 < al < 1:
                lapiz.escribe(c, W / 2 - an / 2 + an * al, base - tam * (.28 + .26 * math.sin(al * an / tam * 7)), min(1, t / .15))
            c.drawString(l, W / 2 - an / 2, base, f, skia.Paint(AntiAlias=True, Color=TINTA))
            c.restore()

    def pintar_elemento(self, c, e, cx, cy, lado, t, ancho=None, tam=50, lineas=2, tarjeta=True):
        """Dibujo con su letrero debajo; (cx, cy) es el centro del conjunto."""
        k = t - e["t"]
        if k <= 0:
            return
        ancho = ancho or lado * 1.3
        if tarjeta and e["dib"]:  # el letrero nunca se sale de su tarjeta
            ancho = min(ancho, max(lado * 1.3, 320 if self.v else 240)) - 16
        if e["dib"]:
            hay = bool(e["texto"])
            y = cy - (tam * .85 if hay else 0)
            if tarjeta:
                z = rebote(k / .35)
                nl = len(encajar(limpio(e["texto"]), ancho, lineas, tam)[0]) if hay else 0
                an, al = (max(lado * 1.12, ancho + 16) + 14 if hay else lado * 1.1), lado * 1.06 + nl * tam * 1.12 + 26
                c.save()
                c.translate(cx, y - lado * .53 - 8 + al / 2)
                c.rotate(1.2 * math.sin(cx * .7 + cy) + .5 * math.sin(t * 1.1))
                c.scale(z, z)
                caja(c, skia.Rect.MakeXYWH(-an / 2 + 7, -al / 2 + 9, an, al), 0x22000000, 0, 0, 30)
                caja(c, skia.Rect.MakeXYWH(-an / 2, -al / 2, an, al), 0xFFFFFFFF, ancho=5, radio=30)
                c.restore()
            e["xy"] = (cx, y)
            e["dib"].vivo(c, cx, y, lado * .94, k / TRAZA, k)
            if hay:
                texto(c, e["texto"], cx, y + lado / 2 + 2, ancho, lineas, tam, alfa=suave((k - .35) / .35))
        else:
            z = rebote(k / .4)
            c.save()
            c.translate(cx, cy)
            c.scale(z, z)
            an = min(ancho, lado * 1.35)
            caja(c, skia.Rect.MakeXYWH(-an / 2, -lado * .3, an, lado * .6), self.acento)
            texto(c, e["texto"], 0, 0, an - 40, 3, int(tam * 1.25), centrar_v=True)
            c.restore()

    def pintar_subtitulo(self, c, t):
        for t0, t1, quien, tx, _ in self.frases:
            if t0 <= t < t1 + .12:
                trozos = trocear(limpio(tx), 40 if self.v else 62)
                pesos = [len(x) + 4 for x in trozos]
                k, ac = (t - t0) / (t1 - t0) * sum(pesos), 0
                for x, p in zip(trozos, pesos):
                    if k < ac + p or x is trozos[-1]:
                        self._sub(c, x, max(0, min(.999, (k - ac) / p)))
                        return
                    ac += p

    def _sub(self, c, tx, k=1.0):
        """k: qué parte del trozo ya se dijo; la palabra actual va en amarillo."""
        W = self.W
        ls, tam = encajar(tx, W * (.84 if self.v else .8), 2, 64 if self.v else 54)
        f = fuente(tam)
        an, alto = max(f.measureText(l) for l in ls) + 64, tam * 1.12
        al, cy = len(ls) * alto + 30, 1510 if self.v else 985
        caja(c, skia.Rect.MakeXYWH(W / 2 - an / 2, cy - al / 2, an, al), 0xF21B1B1F, 0, 0, 24)
        total, ac, y = sum(len(l) + 1 for l in ls), 0, cy - len(ls) * alto / 2
        for l in ls:
            x = W / 2 - f.measureText(l) / 2
            for p in l.split(" "):
                ahora = ac <= k * total < ac + len(p) + 1
                ac += len(p) + 1
                w = f.measureText(p)
                if ahora:
                    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 8, y + 5, w + 16, tam * 1.02), 10, 10)
                    c.drawRRect(rr, _pinta(1, 0xFFFFD24D, True))
                c.drawString(p, x, y + tam * .86, f, skia.Paint(AntiAlias=True, Color=TINTA if ahora else 0xFFFFFFFF))
                x += w + f.measureText(" ")
            y += alto

    def pintar(self, c, t):
        # acercamiento lento de cámara
        lapiz.nuevo()
        z = 1 + .035 * min(1, t / max(1, self.dur))
        c.save()
        c.translate(self.W / 2, self.suelo * .72)
        c.scale(z, z)
        c.translate(-self.W / 2, -self.suelo * .72)
        self.fondo(c, t)
        self.contenido(c, t)
        c.restore()
        self.pintar_titulo(c, t)
        self.pintar_subtitulo(c, t)
        lapiz.pintar(c, self.W, self.H)


def _arco(x1, y1, xm, ym, x2, y2):
    p = skia.Path()
    p.moveTo(x1, y1)
    p.cubicTo(x1 + (xm - x1) * .4, ym, x2 - (x2 - xm) * .4, ym, x2, y2)
    return p


def trocear(t, largo):
    """Parte una frase en subtítulos cortos, prefiriendo las comas."""
    if len(t) <= largo:
        return [t]
    n = math.ceil(len(t) / largo)
    out, act, meta = [], "", len(t) / n
    for p in t.split():
        if act and (len(act) + len(p) + 1 > largo or (act[-1] in ",;:" and len(act) > meta * .55)):
            out.append(act)
            act = p
        else:
            act = (act + " " + p).strip()
    if out and len(act) < 12 and len(out[-1]) + len(act) < largo * 1.3:
        out[-1] += " " + act
    else:
        out.append(act)
    return out


# ------------------------------------------------------------------ tipos de escena
class Portada(Escena):
    def guion_prota(self):
        return [(0, "saluda", "feliz"), (1.9, "explica", "feliz")]

    def preparar(self):
        for i, e in enumerate(self.elem):
            e["t"] = 1.5 + i * 1.1
        super().preparar()

    def pintar_titulo(self, c, t):
        W = self.W
        cx, an = (W / 2, W * .86) if self.v else (W * .37, W * .60)
        cy = 420 if self.v else 330
        ls, tam = encajar(self.titulo, an, 4 if self.v else 3, 138, True)
        f = fuente(tam, True)
        y = cy - len(ls) * tam * 1.05 / 2
        for i, l in enumerate(ls):
            k = (t - .05 - i * .5) / .5
            w = f.measureText(l)
            base = y + tam * .86 + i * tam * 1.05
            trazo(c, [(cx - w / 2 - 10, base - tam * .12), (cx + w / 2 + 10, base - tam * .2)], suave(k - .3), tam * .42, self.acento)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(0, 0, cx - w / 2 + (w + 20) * suave(k), self.H))
            if 0 < k < 1:
                lapiz.escribe(c, cx - w / 2 + w * suave(k), base - tam * (.28 + .26 * math.sin(suave(k) * w / tam * 7)))
            c.drawString(l, cx - w / 2, base, f, skia.Paint(AntiAlias=True, Color=TINTA))
            c.restore()

    def contenido(self, c, t):
        W, n = self.W, len(self.elem[:3])
        cx, paso, y = (W / 2, 300, 830) if self.v else (W * .37, 300, 690)
        for i, e in enumerate(self.elem[:3]):
            self.pintar_elemento(c, dict(e, texto="") if e["dib"] else e, cx + (i - (n - 1) / 2) * paso, y, 250, t)
        S = self.suelo
        self.adornos(c, t, [(120, S - 330, 150), (W - 120, S - 330, 150), (170, S - 110, 150), (W - 170, S - 110, 150)] if self.v else [(W * .66, S - 90, 130), (W * .95, S - 90, 130)])
        self.prota.pintar(c, W * (.5 if self.v else .83), self.suelo, 440 if self.v else 640, t, self.boca(t))


class Explica(Escena):
    def guion_prota(self):
        return super().guion_prota(senalar=not self.v)

    def contenido(self, c, t):
        W, n = self.W, len(self.elem[:4])
        el = self.elem[:4]
        alto = 430 if self.v else 540
        if n == 0:
            self.prota.pintar(c, W / 2, self.suelo, 600, t, self.boca(t))
            return
        if self.v:
            zona, px = (40, self.arriba + 20, W - 40, self.suelo - alto - 30), W / 2
        else:
            zona, px = (W * .31, self.arriba, W * .97, self.suelo - 20), W * .16
        filas = [[1], [2], [3], [2, 2]][n - 1]
        if self.v and n == 3:
            filas = [2, 1]
        if self.v and n == 2:
            filas = [2]
        al = (zona[3] - zona[1]) / len(filas)
        k = 0
        for fi, cant in enumerate(filas):
            an = (zona[2] - zona[0]) / cant
            lado = min(an * .82, al * (.66 if len(filas) > 1 else .74), 470)
            for j in range(cant):
                self.pintar_elemento(c, el[k], zona[0] + an * (j + .5), zona[1] + al * (fi + .5), lado, t, an * .92, 66 if len(filas) == 1 else 54, 2 if len(filas) == 1 else 1)
                k += 1
        S = self.suelo
        if self.v:
            self.adornos(c, t, [(112, S - 360, 150), (W - 112, S - 360, 150)] if self.ocupado(t) else [(135, S - 330, 170), (W - 135, S - 330, 170), (170, S - 110, 160), (W - 170, S - 110, 160)])
        self.pintar_prota(c, px, alto, t, self.objeto())


class Actua(Escena):
    """El personaje vive la situación en su lugar, con lo que pasa a su alrededor."""

    def preparar(self):
        super().preparar()
        a = self.d.get("accion", "explica")
        self.suc = self.d.get("suceso") or "ninguno"
        if self.suc in ("caida", "caida_frenada"):
            self.elem = self.elem[:1]
        emo = self.d.get("emocion") or EMOCION_DE.get(a, "feliz")
        self.otros = [Muneco([(0, a if a != "duerme" else "quieto", emo)], 1 + i, 1.3 + i * .9, self.acc) for i in range(max(0, min(2, int(self.d.get("personajes", 1) or 1) - 1)))]
        if self.suc in ("objeto_cae", "caida", "caida_frenada", "electricidad"):
            self.efectos.append((min(2.2, self.dur * .3) + .5, "pop", .2))

    def lugar(self):
        f = super().lugar()
        return "altura" if self.d.get("suceso") in ("caida", "caida_frenada") and f not in ("obra",) else f

    def guion_prota(self):
        a = self.d.get("accion", "explica")
        ini = (0, a, self.d.get("emocion") or EMOCION_DE.get(a, "feliz"))
        if self.d.get("actos"):
            return self.actuacion(ini, a)
        if a in ("levanta_mal", "levanta_bien", "empuja", "escribe", "trepa", "duerme", "sentado", "resbala", "agachado", "corre", "baila"):
            return [ini]  # la acción es la escena
        return self.actuacion(ini, a)

    def contenido(self, c, t):
        W, S, el, a = self.W, self.suelo, self.elem[:2], self.d.get("accion")
        if self.suc in ("caida", "caida_frenada"):
            suceso_altura(c, self, t, self.dur, texto, self.suc == "caida_frenada")
            for e in el:
                self.pintar_elemento(c, e, W * (.78 if self.v else .88), 520 if self.v else 380, 230, t, W * .36, 50)
            return
        solo = not self.otros
        alto = 500 if self.v else (500 if not solo else 560)
        alto *= 1.15 if a == "duerme" else 1
        cx = W / 2
        cabeza = S - alto - (30 if "casco" in self.acc else 0) + (alto * .22 if a in ("sentado", "escribe", "agachado", "levanta_bien") else 0) + (alto * .3 if a == "levanta_mal" else 0)
        if self.v:
            for i, e in enumerate(el):
                self.pintar_elemento(c, e, W * ((i + .5) / len(el)), 545, 270 if len(el) > 1 else 320, t, W * .42 if len(el) > 1 else W * .8, 54)
            self.adornos(c, t, ([(120, S - 620, 170), (W - 120, S - 620, 170)] if self.ocupado(t) else [(130, S - 370, 185), (W - 130, S - 370, 185), (160, S - 120, 170), (W - 160, S - 120, 170)]) if solo and self.suc in ("ninguno", "idea", "alerta", "objeto_cae") else [(120, S - 620, 160), (W - 120, S - 620, 160)] if not el else [])
        else:
            for i, e in enumerate(el):
                self.pintar_elemento(c, e, W * (.84 if i == 0 else .16), 480, 300, t, W * .27, 60)
            self.adornos(c, t, [(W * .33, S - 90, 130), (W * .67, S - 90, 130)])
        if a in ("camina", "corre"):
            cx = -200 + (W / 2 + 200) * suave(min(1, t / (2.0 if a == "camina" else 1.2)))
        detras = self.suc in ("sol", "tormenta", "trafico", "derrame", "fuego", "dinero", "engranajes", "crecimiento", "microbios")
        if detras and not (self.suc == "trafico" and self.haciendo_ahora(t) == "maneja"):
            suceso(c, self, self.suc, t, self.dur, cx, cabeza, texto, self.acc)
        if a == "escribe":  # su escritorio
            c.drawRect(skia.Rect.MakeXYWH(cx + alto * .16, S - alto * .37, alto * .52, 16), _pinta(1, 0xFFB98A5E, True))
            c.drawRect(skia.Rect.MakeXYWH(cx + alto * .16, S - alto * .37, alto * .52, 16), _pinta(4))
            for x in (.22, .63):
                trazo(c, [(cx + alto * x, S - alto * .34), (cx + alto * x, S)], 1, 6)
            ico(c, self.d.get("objeto") or "laptop", cx + alto * .43, S - alto * .47, alto * .25)
        if a in ("levanta_mal", "levanta_bien", "empuja"):
            lado = alto * (.30 if a != "empuja" else .62)
            sube = 0 if a == "empuja" else alto * (.20 + .05 * math.sin(t * 2))
            c.drawRect(skia.Rect.MakeXYWH(cx + alto * (.13 if a != "empuja" else .42), S - lado * .85 - sube, lado, lado * .85), _pinta(1, 0xFFD7AE7C, True))
            c.drawRect(skia.Rect.MakeXYWH(cx + alto * (.13 if a != "empuja" else .42), S - lado * .85 - sube, lado, lado * .85), _pinta(5))
        if a == "trepa":  # escalera
            for x in (-62, 62):
                trazo(c, [(cx + x, S), (cx + x, S - alto * 1.45)], 1, 11, 0xFFB98A5E)
            for i in range(9):
                trazo(c, [(cx - 62, S - 40 - i * alto * .165), (cx + 62, S - 40 - i * alto * .165)], 1, 9, 0xFFB98A5E)
        sep = 270 if self.v else 320
        grupo = self.otros[:1] + [self.prota] + self.otros[1:]
        for i, m in enumerate(grupo):
            x = cx + (i - (len(grupo) - 1) / 2) * sep
            y = S - (90 + 40 * math.sin(t * .8)) if a == "trepa" else S
            if m is self.prota and (self.ocupado(t) or self.ocupado(t - .35)):
                self.pintar_prota(c, x, alto * .92, t)
                continue
            m.pintar(c, x + (alto * .3 if a == "duerme" else 0), y, alto * (1 if m is self.prota else .92), t, self.boca(t) if m is self.prota else 0,
                     objeto=self.objeto() if m is self.prota and a not in ("escribe", "levanta_mal", "levanta_bien", "empuja", "trepa", "duerme") else None, sombra=a != "trepa")
        if a == "levanta_mal":
            _dolor(c, cx - alto * .02, S - alto * .50, t)
        if not detras and not (self.suc == "idea" and self.ocupado(t)):
            suceso(c, self, self.suc, t, self.dur, cx, cabeza, texto, self.acc)
        if a == "duerme":
            for i in range(3):
                k = (t * .45 + i / 3) % 1
                texto(c, "z", cx - alto * .30 + k * 90, S - 190 - k * 190, 200, 1, int(44 + 44 * k) // 2 * 2, alfa=math.sin(k * math.pi))


def _dolor(c, x, y, t):
    for i in range(5):
        a = math.pi + .35 + i * .5
        r = 26 + 7 * math.sin(t * 9)
        trazo(c, [(x + r * math.cos(a), y + r * math.sin(a)), (x + (r + 38) * math.cos(a), y + (r + 38) * math.sin(a))], 1, 8, 0xFFE5402F)


class MalBien(Escena):
    """Lado a lado: la forma equivocada y la correcta."""

    def preparar(self):
        super().preparar()
        self.elem = self.elem[:2]
        while len(self.elem) < 2:
            self.elem.append(dict(texto=("Así no", "Así sí")[len(self.elem)], dib=None, clave="", t=.3))
        fin = max((f[1] for f in self.frases), default=self.dur)
        self.elem[0]["t"], self.elem[1]["t"] = .35, max(1.6, min(self.elem[1].get("t", 9), fin * .55))
        a, b = self.d.get("accion", "duda"), self.d.get("accion_bien") or "explica"
        self.mal = Muneco([(0, a, EMOCION_DE.get(a, "preocupado"))], 0, .3)
        self.bien = Muneco([(0, b, "feliz")], 0, .9, self.acc)
        self.efectos = [(self.elem[0]["t"], "pop", .2), (self.elem[1]["t"], "pop", .2)]

    def contenido(self, c, t):
        W, S = self.W, self.suelo
        for i, (e, m) in enumerate(zip(self.elem, (self.mal, self.bien))):
            if self.v:
                al = (S - self.arriba) / 2
                r = skia.Rect.MakeXYWH(45, self.arriba + 4 + i * al, W - 90, al - 26)
            else:
                r = skia.Rect.MakeXYWH(W * (.04 if i == 0 else .515), self.arriba, W * .445, S - self.arriba - 20)
            k = (t - e["t"]) / .4
            if k <= 0:
                continue
            z = rebote(k)
            c.save()
            c.translate(r.centerX(), r.centerY())
            c.scale(z, z)
            c.translate(-r.centerX(), -r.centerY())
            caja(c, r, (0xFFFFE3DE, 0xFFE0F5E3)[i], (0xFFD6453D, 0xFF2EA35A)[i], 9, 36)
            alto = r.height() * (.74 if self.v else .62)
            piso = r.bottom() - 34
            px = r.left() + (r.width() * .27 if self.v else r.width() * .5)
            trazo(c, [(r.left() + 50, piso), (r.right() - 50, piso)], 1, 4, 0xFF9A968C)
            m.pintar(c, px, piso, alto, t, self.boca(t) if (i == 1) == (t > self.elem[1]["t"]) else 0)
            pose = self.d.get("accion") if i == 0 else self.d.get("accion_bien")
            if pose in ("levanta_mal", "levanta_bien"):
                b = skia.Rect.MakeXYWH(px + alto * .13, piso - alto * .46, alto * .29, alto * .25)
                c.drawRect(b, _pinta(1, 0xFFD7AE7C, True))
                c.drawRect(b, _pinta(4))
                if i == 0:
                    _dolor(c, px, piso - alto * .50, t)
            tx, ty, an = (r.left() + r.width() * .72, r.centerY() + 40, r.width() * .48) if self.v else (r.centerX(), r.top() + 105, r.width() * .8)
            if e["dib"] and self.v:
                e["dib"].vivo(c, tx, ty - 95, 180, (t - e["t"] - .2) / TRAZA, t - e["t"])
                ty += 75
            texto(c, e["texto"], tx, ty, an, 2, 58, centrar_v=True)
            q = suave((t - e["t"] - .5) / .4)
            mx, my = (r.right() - 80, r.top() + 75) if self.v else (r.left() + 85, r.top() + 85)
            if i == 0:
                trazo(c, [(mx - 36, my - 36), (mx + 36, my + 36)], min(1, q * 2), 17, 0xFFD6453D)
                trazo(c, [(mx + 36, my - 36), (mx - 36, my + 36)], max(0, q * 2 - 1), 17, 0xFFD6453D)
            else:
                trazo(c, [(mx - 40, my), (mx - 12, my + 32), (mx + 44, my - 40)], q, 17, 0xFF2EA35A)
            c.restore()


class Pasos(Escena):
    def preparar(self):
        self.sonar_elementos()
        self.elem = self.elem[:5 if not self.v else 4]
        ac = self.d.get("accesorios") or []
        self.prota = Muneco([(0, "camina", "feliz")], self.d.get("estilo", 0), 0, ac)
        self.haciendo = []
        fijos = self.d.get("actos") or []
        for n, e in enumerate(self.elem):  # el gesto sale del letrero del paso o de lo que se narra en ese momento
            dichas = [p for t, p in self.palabras() if e["t"] - .4 <= t < e["t"] + 2.6]
            frase = next((f[3] for f in self.frases if f[0] - .5 <= e["t"] + .6 < f[1] + .3), "")
            comp = accion_de(e["texto"]) or accion_de(frase)
            a = next((x for x in map(acto_de, _norm(e["texto"]).split() + dichas) if x and x[0] not in ("niega", "camina", "corre")), None) or ("senala_arriba", "feliz")
            if n < len(fijos):
                a = (fijos[n], "feliz")
            if comp:
                a = (comp, "feliz")
            self.haciendo.append(Muneco([(0, a[0], a[1])], self.d.get("estilo", 0), 0, ac))
            self.haciendo[-1].en_mano = self.en_mano

    def contenido(self, c, t):
        W, n, el = self.W, len(self.elem), self.elem
        if not n:
            return
        if self.v:
            y0, y1 = self.arriba + 10, self.suelo - 375
            al = (y1 - y0) / n
            lado = min(al * .84, 250)
            for i, e in enumerate(el):
                cy = y0 + al * (i + .5)
                k = t - e["t"]
                if k > 0:
                    z = rebote(k / .35)
                    c.save()
                    c.translate(W / 2, cy)
                    c.scale(z, z)
                    caja(c, skia.Rect.MakeXYWH(-W / 2 + 36, -al / 2 + 9, W - 72, al - 18), 0xF2FFFFFF, ancho=5, radio=30)
                    c.restore()
                self.pintar_elemento(c, dict(e, texto="") if e["dib"] else e, 320, cy, lado * .92, t, tarjeta=False)
                self._numero(c, i, 110, cy, k)
                if k > 0 and e["dib"]:
                    texto(c, e["texto"], 480, cy, W - 590, 3, 60, alfa=suave((k - .3) / .3), izq=True, centrar_v=True)
            xs = [W * (.2 + .6 * i / max(1, n - 1)) for i in range(n)]
            alto = 330
        else:
            an = (W - 120) / n
            lado = min(an * .72, 330)
            cy = self.arriba + 190
            xs = [60 + an * (i + .5) for i in range(n)]
            for i, e in enumerate(el):
                self.pintar_elemento(c, e, xs[i], cy + 40, lado, t, an * .90, 60)
                self._numero(c, i, xs[i] - lado * .5, cy - lado * .5 + 6, t - e["t"])
                if i + 1 < n:
                    flecha(c, (xs[i] + lado * .52, cy), (xs[i + 1] - lado * .55, cy), (t - el[i + 1]["t"] + .3) / .5)
            alto = 250
        # el muñeco camina hasta cada paso
        i = max([j for j, e in enumerate(el) if t >= e["t"]], default=0)
        ini = xs[i - 1] if i else -140
        dura = max(.9, abs(xs[i] - ini) / (alto * 1.15))  # el tiempo depende de la distancia: los pies no patinan
        k = (t - el[i]["t"]) / dura
        x = ini + (xs[i] - ini) * (k * k * (3 - 2 * k) if 0 < k < 1 else max(0, min(1, k)))
        if k < 1:
            self.prota.pintar(c, x, self.suelo, alto, abs(x - ini) / (alto * .78) / .95, self.boca(t))
        else:
            m = self.haciendo[i]
            llega = el[i]["t"] + dura
            m.guion = [(0, "camina", "feliz"), (llega, *m.guion[-1][1:])]
            m.semilla = abs(xs[i] - ini) / (alto * .78) / .95 - llega
            self.pintar_prota(c, x, alto, t, m=m)

    def _numero(self, c, i, x, y, k):
        if k <= 0:
            return
        z = rebote(k / .4)
        c.save()
        c.translate(x, y)
        c.scale(z, z)
        c.drawCircle(0, 0, 38, _pinta(1, self.acento, True))
        c.drawCircle(0, 0, 38, _pinta(5))
        texto(c, str(i + 1), 0, -2, 80, 1, 54, centrar_v=True)
        c.restore()


class Compara(Escena):
    def preparar(self):
        self.elem = self.elem[:2]
        super().preparar()

    def guion_prota(self):
        return self.actuacion((0, "duda", "serio"), "piensa")

    def contenido(self, c, t):
        W = self.W
        colores = [0xFFE3F3FC, 0xFFFFEBE3]
        for i, e in enumerate(self.elem):
            if self.v:
                al = (self.suelo - 350 - self.arriba) / 2
                r = skia.Rect.MakeXYWH(60, self.arriba + 10 + i * al, W - 120, al - 24)
            else:
                r = skia.Rect.MakeXYWH(W * (.05 if i == 0 else .60), self.arriba, W * .35, self.suelo - self.arriba - 40)
            k = (t - e["t"] + .25) / .4
            if k <= 0:
                continue
            c.save()
            c.translate(r.centerX(), r.centerY())
            c.scale(rebote(k), rebote(k))
            c.translate(-r.centerX(), -r.centerY())
            caja(c, r, colores[i])
            c.restore()
            self.pintar_elemento(c, e, r.centerX(), r.centerY(), min(r.height() * .60, r.width() * .7), t, r.width() * .9, 70, tarjeta=False)
        self.prota.pintar(c, W / 2, self.suelo, 310 if self.v else 380, t, self.boca(t))
        if len(self.elem) > 1 and not self.v:
            k = (t - self.elem[1]["t"]) / .4
            if k > 0:
                c.save()
                c.translate(W / 2, self.arriba + 120)
                c.scale(rebote(k), rebote(k))
                texto(c, "VS", 0, 0, 300, 1, 120, titulo=True, centrar_v=True)
                c.restore()


class Dato(Escena):
    def guion_prota(self):
        a = self.d.get("accion", "asustado")
        a = a if a not in ("explica", "quieto") else "asustado"
        g = self.actuacion((0, "senala", "feliz"), "senala")
        if len(g) == 1:
            g += [(1.3, a, self.d.get("emocion") or EMOCION_DE.get(a, "feliz")), (3.4, "senala", "feliz")]
        return g

    def contenido(self, c, t):
        W = self.W
        cifra = limpio(str(self.d.get("cifra", "")))
        m = re.fullmatch(r"(\D*)(\d{1,6})(\D*)", cifra)
        if m and int(m.group(2)) > 3 and not (len(m.group(2)) == 4 and 1000 <= int(m.group(2)) <= 2100):  # los años no se cuentan
            cifra_t = f"{m.group(1)}{round(int(m.group(2)) * suave(t / 1.2))}{m.group(3)}"
        else:
            cifra_t = cifra
        cx, cy, an = (W / 2, 560, W * .8) if self.v else (W * .60, 390, W * .56)
        ls, tam = encajar(cifra, an * .80, 1, 230, True, 120)
        if fuente(tam, True).measureText(cifra) > an * .80:
            ls, tam = encajar(cifra, an * .80, 2, 120, True, 60)
        f = fuente(tam, True)
        ancho = max(f.measureText(l) for l in ls) if ls else 0
        z = rebote(t / .5)
        c.save()
        c.translate(cx, cy)
        c.scale(z, z)
        rx, ry = max(200, ancho * .66), tam * .62 * max(1, len(ls)) + 40
        c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), _pinta(1, self.acento, True))
        c.restore()
        p = skia.Path()
        p.addArc(skia.Rect.MakeLTRB(cx - rx - 14, cy - ry - 12, cx + rx + 14, cy + ry + 12), -80, 352)
        pt = _pinta(6)
        recortar(pt, suave((t - .3) / .8))
        c.drawPath(p, pt)
        texto(c, cifra_t, cx, cy, an * .80, len(ls), tam, titulo=True, centrar_v=True, alfa=suave(t / .3))
        y = cy + ry + 50
        el = self.elem[:2]
        if el and el[0]["dib"]:
            e = el[0]
            lado = 230 if self.v else 210
            if t > e["t"]:
                caja(c, skia.Rect.MakeXYWH(cx - an * .5, y - 12, an, lado + 24), 0xF2FFFFFF, ancho=5, radio=34)
            self.pintar_elemento(c, dict(e, texto=""), cx - (an * .32 if e["texto"] else 0), y + lado / 2, lado, t, tarjeta=False)
            if e["texto"]:
                texto(c, e["texto"], cx - an * .32 + lado * .62, y + lado / 2, an * .62, 3, 60, izq=True, centrar_v=True, alfa=suave((t - e["t"] - .3) / .3))
        elif el:
            texto(c, el[0]["texto"], cx, y, an, 2, 62, alfa=suave((t - el[0]["t"]) / .3))
        self.pintar_prota(c, W * (.5 if self.v else .17), 420 if self.v else 540, t)


class Dialogo(Escena):
    def preparar(self):
        self.sonar_elementos()
        self.p = {}
        for q, est, em in (("A", 0, self.d.get("emocion") or "feliz"), ("B", 1, "feliz")):
            g = [(0, "quieto", em)]
            for f in self.frases:
                g.append((f[0], "explica" if f[2] == q else "quieto", em))
            self.p[q] = Muneco(g, est, 0 if q == "A" else 1.4, self.d.get("accesorios") or [])
        self.hablan = {f[2] for f in self.frases if f[2] in "AB"}

    def contenido(self, c, t):
        W = self.W
        alto = 470 if self.v else 410
        xs = {"A": W * (.27 if self.v else .24), "B": W * (.73 if self.v else .76)}
        for i, e in enumerate(self.elem[:1]):
            self.pintar_elemento(c, e, W / 2, 1100 if self.v else 690, 210 if self.v else 300, t, W * .24)
        for q in "AB":
            self.p[q].pintar(c, xs[q], self.suelo, alto, t, self.boca(t, q), 1 if q == "A" else -1)
        for t0, t1, q, tx, _ in self.frases:
            if q in "AB" and t0 - .1 <= t < t1 + .2:
                z = rebote((t - t0 + .1) / .35)
                cabeza = self.suelo - alto - 40
                an = W * (.84 if self.v else .46)
                ls, tam = encajar(limpio(tx), an - 80, 4, 66 if self.v else 58)
                f = fuente(tam)
                aw = max(320, max(f.measureText(l) for l in ls) + 80)
                ah = len(ls) * tam * 1.12 + 50
                bx = min(max(xs[q], aw / 2 + 40), W - aw / 2 - 40)
                by = max(cabeza - 50 - ah / 2, self.arriba - 25 + ah / 2)
                c.save()
                c.translate(xs[q], cabeza)
                c.scale(z, z)
                c.translate(-xs[q], -cabeza)
                r = skia.Rect.MakeXYWH(bx - aw / 2, by - ah / 2, aw, ah)
                cola = skia.Path()
                d = 1 if q == "A" else -1
                cola.moveTo(xs[q] + 34 * d, by + ah / 2 - 4)
                cola.lineTo(xs[q] + 14 * d, cabeza + 4)
                cola.lineTo(xs[q] + 84 * d, by + ah / 2 - 4)
                caja(c, r, 0xFFFFFFFF, radio=44)
                c.drawPath(cola, _pinta(1, 0xFFFFFFFF, True))
                c.drawPath(cola, _pinta(5))
                texto(c, tx, bx, by, an - 80, 4, 66 if self.v else 58, centrar_v=True)
                c.restore()

    def pintar_subtitulo(self, c, t):
        # el globo ya muestra lo que dicen los personajes
        for f in self.frases:
            if f[2] not in "AB" and f[0] <= t < f[1] + .1:
                super().pintar_subtitulo(c, t)


class Resumen(Escena):
    def contenido(self, c, t):
        W, el = self.W, self.elem[:5]
        n = max(1, len(el))
        if self.v:
            x0, y0, y1, an = 90, self.arriba + 20, self.suelo - 470, W - 180
        else:
            x0, y0, y1, an = W * .36, self.arriba + 10, self.suelo - 30, W * .60
        al = min(170 if not self.v else 180, (y1 - y0) / n)
        y0 += ((y1 - y0) - al * n) / 2
        caja(c, skia.Rect.MakeLTRB(x0 - 40, y0 - 14, min(W - 24, x0 + an + 20), y0 + al * n + 14), 0xF2FFFFFF, ancho=5, radio=34)
        for i, e in enumerate(el):
            k = t - e["t"]
            if k <= 0:
                continue
            cy = y0 + al * (i + .5)
            q = 30
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, cy - q, 2 * q, 2 * q), 10, 10), _pinta(5))
            trazo(c, [(x0 + 8, cy - 2), (x0 + 26, cy + 20), (x0 + 74, cy - 40)], suave((k - .5) / .35), 10, 0xFF2EA35A)
            tx = x0 + 105
            if e["dib"]:
                lado = min(al * .92, 140)
                e["dib"].vivo(c, tx + lado / 2, cy, lado * .92, k / TRAZA, k)
                tx += lado + 24
            texto(c, e["texto"], tx, cy, x0 + an - tx, 2, 68, alfa=suave(k / .3), izq=True, centrar_v=True)
        self.pintar_prota(c, W * (.5 if self.v else .17), 420 if self.v else 540, t)


class Cierre(Escena):
    def guion_prota(self):
        return [(0, "celebra", "feliz"), (1.8, "saluda", "feliz")]

    def preparar(self):
        super().preparar()
        self.am = [Muneco([(0, "saluda" if i else "celebra", "feliz")], i + 1, i + .5) for i in range(2)]

    def contenido(self, c, t):
        W = self.W
        alto = 480 if self.v else 520
        sep = 300 if self.v else 380
        for i in range(34):  # confeti
            x = (i * 397 + 50) % W + 24 * math.sin(t * 2 + i)
            y = ((i * 211) % 900 + t * (120 + (i * 37) % 90)) % (self.suelo - 40)
            c.save()
            c.translate(x, y)
            c.rotate(t * 130 + i * 40)
            c.drawRect(skia.Rect.MakeXYWH(-9, -5, 18, 10), _pinta(1, ACENTOS[i % 5], True))
            c.restore()
        self.am[0].pintar(c, W / 2 - sep, self.suelo, alto * .86, t)
        self.am[1].pintar(c, W / 2 + sep, self.suelo, alto * .86, t)
        self.prota.pintar(c, W / 2, self.suelo, alto, t, self.boca(t))


TIPOS = dict(portada=Portada, explica=Explica, actua=Actua, mal_bien=MalBien, pasos=Pasos, compara=Compara, dato=Dato, dialogo=Dialogo, resumen=Resumen, cierre=Cierre)
FONDOS = tuple(LUGARES)
