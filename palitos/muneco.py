"""El muñequito de palitos: poses, expresiones y dibujo."""
import math
import skia

TINTA = 0xFF111111
BRAZO, PIERNA, TORSO, RX, RY = 17.0, 21.5, 28.0, 19.0, 14.2
ALTO = 2 * PIERNA + TORSO + 2 * RY  # unidades de alto del muñeco
s, cs = math.sin, math.cos


def _oscila(t, v=1.0, f=0.0):
    return s(t * v * 2 * math.pi + f)


# Cada pose devuelve ángulos en grados (0 = abajo, 90 = derecha, 180 = arriba):
# brazo izq (alto, bajo), brazo der (alto, bajo), pierna izq (muslo, canilla), pierna der, inclinación, cabeza, giro, salto
def _p(li, ld, pi=(-15, -14), pd=(15, 14), lean=0, cab=0, giro=0, salto=0):
    return [*li, *ld, *pi, *pd, lean, cab, giro, salto]


def quieto(t):
    o = _oscila(t, .35)
    return _p((-24 - 2 * o, -15), (24 + 2 * o, 15), cab=2 * o)


def explica(t):
    a, b = _oscila(t, .55), _oscila(t, .8, 1)
    return _p((-38 - 9 * a, -82 - 16 * b), (38 + 10 * b, 84 + 18 * a), cab=3 * a, lean=1.5 * b)


def senala(t):
    o = _oscila(t, .9)
    return _p((-22, -8), (92 + 3 * o, 101 + 5 * o), lean=2, cab=4)


def senala_arriba(t):
    o = _oscila(t, .9)
    return _p((-30, 25), (84 + 3 * o, 160 + 5 * o), cab=-4)


def piensa(t):
    o = _oscila(t, .3)
    return _p((-20, 58), (56, 214 + 5 * o), cab=7 + 3 * o)


def saluda(t):
    o = _oscila(t, 1.7)
    return _p((-38, 30), (80, 146 + 20 * o), cab=4 * _oscila(t, .8))


def celebra(t):
    o = abs(_oscila(t, .9))
    return _p((-80 - 12 * o, -158), (80 + 12 * o, 158), pi=(-20 - 14 * o, -12 + 8 * o), pd=(20 + 14 * o, 12 - 8 * o), salto=11 * o)


def triste(t):
    o = _oscila(t, .25)
    return _p((-36, 34), (36, -34), pi=(-7, -7), pd=(7, 7), cab=9 + 2 * o, lean=3)


def asustado(t):
    o = _oscila(t, 5)
    return _p((-84 + 2 * o, -158), (84 - 2 * o, 158), pi=(-34, -4 + o), pd=(34, 4 - o), cab=2 * o)


def duda(t):
    o = _oscila(t, .5)
    return _p((-52, -112 - 8 * o), (52, 112 + 8 * o), cab=-8 + 3 * o)


def camina(t):
    a = _oscila(t, .95)
    b = _oscila(t, .95, math.pi)
    return _p((30 * b, 30 * b + 22), (30 * a, 30 * a + 22),
              pi=(27 * a, 27 * a - 34 * max(0, cs(t * .95 * 2 * math.pi))), pd=(27 * b, 27 * b - 34 * max(0, -cs(t * .95 * 2 * math.pi))), lean=4)


def corre(t):
    v = 1.7
    a, b = _oscila(t, v), _oscila(t, v, math.pi)
    k = cs(t * v * 2 * math.pi)
    return _p((55 * b, 55 * b + 85), (55 * a, 55 * a + 85), pi=(48 * a, 48 * a - 20 - 60 * max(0, k)), pd=(48 * b, 48 * b - 20 - 60 * max(0, -k)),
              lean=14, salto=3 * abs(k))


def baila(t):
    a = _oscila(t, .9)
    return _p((-78 + 26 * a, -105 + 45 * a), (78 + 26 * a, 105 + 45 * a), pi=(-24 - 8 * a, -4), pd=(24 - 8 * a, 4), lean=9 * a, cab=-8 * a)


def agachado(t):
    o = _oscila(t, 3)
    return _p((-84, 184 + o), (84, -184 - o), pi=(-72, 22), pd=(72, -22), lean=0, cab=4)


def sentado(t):
    o = _oscila(t, .4)
    return _p((-24, 38 + 3 * o), (34, 66 + 3 * o), pi=(74, 0), pd=(88, 4), cab=2 * o)


def duerme(t):
    o = _oscila(t, .22)
    return _p((-8, -4), (10 + 2 * o, 6), pi=(-5, -5), pd=(5, 5), giro=-90)


def carga(t):
    o = _oscila(t, .7)
    return _p((-84, -164 + o), (84, 164 - o), pi=(-17 - o, -10), pd=(17 + o, 10))


def patea(t):
    o = max(0, _oscila(t, .7))
    return _p((-60, -95), (62, 88), pi=(-8, -8), pd=(18 + 60 * o, 12 + 66 * o), lean=-9 * o)


def brazos_cruzados(t):
    o = _oscila(t, .3)
    return _p((-34, 72 + o), (34, -66 - o), cab=-3 + 2 * o)


POSES = dict(quieto=quieto, explica=explica, senala=senala, senala_arriba=senala_arriba, piensa=piensa, saluda=saluda,
             celebra=celebra, triste=triste, asustado=asustado, duda=duda, camina=camina, corre=corre, baila=baila,
             agachado=agachado, sentado=sentado, duerme=duerme, carga=carga, patea=patea, brazos_cruzados=brazos_cruzados)
EMOCIONES = ("feliz", "triste", "sorpresa", "serio", "enojado", "preocupado")
EMOCION_DE = dict(triste="triste", asustado="sorpresa", agachado="preocupado", duda="serio", piensa="serio", brazos_cruzados="enojado")


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _pinta(ancho, color=TINTA, relleno=False):
    return skia.Paint(AntiAlias=True, Color=color, StrokeWidth=ancho, StrokeCap=skia.Paint.kRound_Cap,
                      StrokeJoin=skia.Paint.kRound_Join, Style=skia.Paint.kFill_Style if relleno else skia.Paint.kStroke_Style)


def _dir(a, l):
    r = math.radians(a)
    return s(r) * l, cs(r) * l


class Muneco:
    """guion: lista de (instante, pose, emocion); se mezcla suavemente entre una y otra."""

    def __init__(self, guion, estilo=0, semilla=0.0):
        self.guion = sorted(guion, key=lambda g: g[0])
        self.estilo = estilo
        self.semilla = semilla

    def _estado(self, t):
        i = 0
        while i + 1 < len(self.guion) and self.guion[i + 1][0] <= t:
            i += 1
        t0, pose, emo = self.guion[i]
        v = POSES[pose](t + self.semilla)
        if i:
            k = (t - t0) / .38
            if k < 1:
                ant = POSES[self.guion[i - 1][1]](t + self.semilla)
                k = suave(k)
                # pequeño rebote para que el cambio tenga vida
                k = k + .10 * math.sin(k * math.pi)
                v = [a + (b - a) * k for a, b in zip(ant, v)]
        return v, pose, emo

    def pintar(self, c, x, suelo, alto, t, boca=0.0, mira=1, objeto=None):
        v, pose, emo = self._estado(t)
        lu, lf, ru, rf, lt, ls, rt, rs, lean, cab, giro, salto = v
        e = alto / ALTO
        # ---- esqueleto en unidades, cadera en (0,0)
        cuello = _dir(180 - lean, TORSO)
        hombro = (cuello[0] * .80, cuello[1] * .80)

        def ext(o, a, b, l):
            d1, d2 = _dir(a, l), _dir(b, l)
            m = (o[0] + d1[0], o[1] + d1[1])
            return o, m, (m[0] + d2[0], m[1] + d2[1])
        bi, bd = ext(hombro, lu, lf, BRAZO), ext(hombro, ru, rf, BRAZO)
        pi, pd = ext((0, 0), lt, ls, PIERNA), ext((0, 0), rt, rs, PIERNA)
        g = math.radians(giro)

        def rot(p):
            return p[0] * cs(g) - p[1] * s(g), p[0] * s(g) + p[1] * cs(g)
        bajos = [rot(p)[1] for p in (pi[2], pd[2], (0, 0))]
        if abs(giro) > 45:
            bajos.append(rot((cuello[0], cuello[1] - RY))[1] + RX)
        base = max(bajos) + 1.2

        c.save()
        c.translate(x, suelo)
        # sombra
        c.drawOval(skia.Rect.MakeXYWH(-17 * e, -2.0 * e, 34 * e, 4.4 * e), _pinta(1, 0x16000000, True))
        c.scale(e * mira, e)
        c.translate(0, -base - salto)
        c.rotate(giro)
        w = 1.75
        tinta = _pinta(w)
        if pose == "sentado":
            c.drawPath(_linea([(-9, 1.6), (13, 1.6)]), _pinta(2.4, 0xFF8A5A34))
            c.drawPath(_linea([(-7, 2), (-9, base - 1)]), _pinta(1.8, 0xFF8A5A34))
            c.drawPath(_linea([(11, 2), (13, base - 1)]), _pinta(1.8, 0xFF8A5A34))
        # piernas y torso
        for pierna in (pi, pd):
            c.drawPath(_miembro(*pierna), tinta)
        c.drawPath(_miembro((0, 0), (cuello[0] * .5 - lean * .06 + .5, cuello[1] * .5), cuello), tinta)
        for pierna, lado in ((pi, -1), (pd, 1)):
            f = pierna[2]
            d = 1 if pose in ("camina", "corre", "sentado", "patea") else lado
            c.save()
            c.translate(f[0] + d * 1.5, f[1])
            c.drawOval(skia.Rect.MakeXYWH(-3.4, -1.7, 6.8, 3.4), _pinta(1, TINTA, True))
            c.restore()
        self._brazos(c, bi, bd, tinta)
        # cabeza
        c.save()
        c.translate(*cuello)
        c.rotate(cab + lean * .5)
        self._cabeza(c, 0, -RY + .4, t, emo, boca, pose == "duerme", w)
        c.restore()
        if pose in ("piensa", "celebra", "saluda", "carga", "senala_arriba", "asustado", "baila", "agachado"):
            self._brazos(c, bi, bd, tinta)
        if objeto is not None:
            m = bd[2]
            objeto.pintar(c, m[0] + 2, m[1] - 8, 26, 1, 0)
        c.restore()

    @staticmethod
    def _brazos(c, bi, bd, tinta):
        for b in (bi, bd):
            c.drawPath(_miembro(*b), tinta)
            c.drawCircle(b[2][0], b[2][1], 2.15, _pinta(1, TINTA, True))

    def _cabeza(self, c, x, y, t, emo, boca, dormido, w):
        c.save()
        c.translate(x, y)
        if self.estilo == 1:  # coleta
            p = skia.Path()
            p.moveTo(-13, -10)
            p.cubicTo(-26, -17, -30, -4, -25, 8)
            p.cubicTo(-24, 2, -20, -3, -16, -4)
            p.close()
            c.drawPath(p, _pinta(1, TINTA, True))
        contorno = skia.Path()
        contorno.addOval(skia.Rect.MakeLTRB(-RX, -RY, RX, RY))
        c.save()
        c.rotate(-3)
        c.drawPath(contorno, _pinta(1, 0xFFFFFFFF, True))
        c.drawPath(contorno, _pinta(w))
        c.restore()
        if self.estilo == 1:  # flequillo
            p = skia.Path()
            p.moveTo(-17.6, -5)
            p.cubicTo(-10, -5, -3, -8, 1, -14)
            p.cubicTo(-8, -15.5, -16, -11, -17.6, -5)
            p.close()
            c.drawPath(p, _pinta(1, TINTA, True))
            c.drawPath(p, _pinta(1))
        elif self.estilo == 2:  # pelo parado
            for i in range(5):
                a = -9 + i * 4.5
                c.drawPath(_linea([(a, -RY * math.sqrt(1 - (a / RX) ** 2) + .3), (a * 1.35, -RY - 5 - (i % 2) * 1.5)]), _pinta(w))
        elif self.estilo == 3:  # gafas
            for ex in (-3.4, 6.6):
                c.drawCircle(ex, -3.2, 4.1, _pinta(1.0))
            c.drawPath(_linea([(.7, -3.4), (2.5, -3.4)]), _pinta(1.0))
        # ojos (parpadeo)
        ciclo = (t + self.semilla * 1.7) % 3.4
        cerrado = dormido or ciclo < .12
        ojos = ((-3.4, -3.0), (6.6, -3.6))
        for ex, ey in ojos:
            if cerrado:
                c.drawPath(_linea([(ex - 1.7, ey), (ex + 1.7, ey)]), _pinta(1.1))
            else:
                c.drawCircle(ex, ey, 1.75 if emo == "sorpresa" else 1.35, _pinta(1, TINTA, True))
        if emo in ("enojado", "preocupado", "triste"):
            k = 1.6 if emo == "enojado" else -1.6
            c.drawPath(_linea([(-6.2, -6.6 - k * .5), (-1.6, -6.6 + k * .7)]), _pinta(1.1))
            c.drawPath(_linea([(9.2, -7.0 - k * .5), (4.6, -7.0 + k * .7)]), _pinta(1.1))
        elif emo == "sorpresa":
            c.drawPath(_curva((-6, -7.6), (-3.6, -9.4), (-1.2, -7.8)), _pinta(1.0))
            c.drawPath(_curva((4.4, -8.2), (6.8, -9.9), (9.2, -8.2)), _pinta(1.0))
        # nariz, como en el dibujo original
        n = skia.Path()
        n.moveTo(1.2, -2.0)
        n.cubicTo(3.6, -1.6, 3.6, 1.4, .6, 1.5)
        c.drawPath(n, _pinta(1.05))
        # boca
        bx = 1.4
        if boca > .10:
            h = 1.2 + 4.6 * min(1, boca)
            an = 5.2 - 1.6 * min(1, boca) if emo != "sorpresa" else 3.2
            r = skia.Rect.MakeXYWH(bx - an, 5.0, an * 2, h)
            c.drawOval(r, _pinta(1, 0xFF3A1414, True))
            if h > 3:
                c.save()
                c.clipRRect(skia.RRect.MakeOval(r), True)
                c.drawOval(skia.Rect.MakeXYWH(bx - an * .7, 5.0 + h * .55, an * 1.4, h * .8), _pinta(1, 0xFFE8746A, True))
                c.restore()
            c.drawOval(r, _pinta(.9))
        elif dormido or emo == "serio":
            c.drawPath(_curva((bx - 4, 6.6), (bx, 6.9), (bx + 4.4, 6.2)), _pinta(1.15))
        elif emo == "sorpresa":
            c.drawOval(skia.Rect.MakeXYWH(bx - 2, 5, 4, 4.6), _pinta(1.1))
        elif emo in ("triste", "preocupado", "enojado"):
            c.drawPath(_curva((bx - 5.4, 8.2), (bx, 4.4), (bx + 5.4, 7.8)), _pinta(1.15))
        else:
            c.drawPath(_curva((bx - 7.6, 5.0), (bx, 11.6), (bx + 7.6, 4.4)), _pinta(1.15))
        c.restore()


def _linea(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    return p


def _curva(a, m, b):
    p = skia.Path()
    p.moveTo(*a)
    p.quadTo(*m, *b)
    return p


def _miembro(a, m, b):
    """Dos segmentos con la articulación redondeada, como trazados a mano."""
    r = .55
    p = skia.Path()
    p.moveTo(*a)
    e1 = (m[0] + (a[0] - m[0]) * r, m[1] + (a[1] - m[1]) * r)
    e2 = (m[0] + (b[0] - m[0]) * r, m[1] + (b[1] - m[1]) * r)
    p.lineTo(*e1)
    p.quadTo(*m, *e2)
    p.lineTo(*b)
    return p
