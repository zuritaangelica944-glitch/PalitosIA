"""El muñequito de palitos: poses, expresiones y dibujo."""
import math
import skia

from .dibujos import buscar, dibujo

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


def _pierna(f):
    """Ciclo de paso natural: f de 0 a 1 (apoyo adelante -> atrás -> vuelo)."""
    f %= 1
    muslo = 25 * cs(f * 2 * math.pi) + 3
    vuelo = max(0, s((f - .5) * 2 * math.pi)) if f > .5 else 0
    apoyo = .12 * max(0, s(f * 4 * math.pi)) if f < .25 else 0
    return muslo + 9 * vuelo, muslo + 9 * vuelo - 46 * vuelo - 20 * apoyo - 2


def camina(t, v=.95):
    f = t * v
    b = cs(f * 2 * math.pi)
    return _p((24 * b, 24 * b + 16 + 10 * max(0, b)), (-24 * b, -24 * b + 16 + 10 * max(0, -b)), pi=_pierna(f), pd=_pierna(f + .5), lean=4 + 1.2 * s(f * 4 * math.pi), cab=-2 * s(f * 4 * math.pi),
              salto=0)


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


def cae(t):
    a = _oscila(t, 2.2)
    return _p((-105 + 30 * a, -150 + 40 * a), (105 + 30 * a, 150 + 40 * a), pi=(-38 + 16 * a, -10 + 24 * a), pd=(42 + 16 * a, 70 + 24 * a), giro=14 * _oscila(t, .8), salto=2)


def trepa(t):
    a = _oscila(t, .7)
    return _p((-60 - 14 * a, -168), (60 - 14 * a, 168), pi=(-34 - 16 * a, 14), pd=(34 - 16 * a, -14))


def escribe(t):
    a = _oscila(t, 3.4)
    return _p((28, 82 + 5 * a), (34, 88 - 5 * a), pi=(74, 0), pd=(88, 4), lean=5, cab=4)


def levanta_mal(t):
    o = _oscila(t, .6)
    return _p((14, 6), (24, 14), pi=(-7, -5), pd=(7, 5), lean=78 - 8 * o, cab=-22)


def levanta_bien(t):
    o = .5 + .5 * _oscila(t, .3)
    return _p((30, 62), (38, 66), pi=(-20 - 40 * o, -6 + 26 * o), pd=(28 + 44 * o, 4 - 24 * o), lean=7)


def resbala(t):
    o = _oscila(t, 1.6)
    return _p((-120 + 24 * o, -150), (112 - 24 * o, 150), pi=(-6, -2), pd=(72 + 10 * o, 84), lean=-32, cab=8)


def telefono(t):
    o = _oscila(t, .5)
    return _p((-26 - 4 * o, 30), (54, 196 + 3 * o), cab=6)


def empuja(t):
    a = _oscila(t, .8)
    return _p((78, 88), (86, 92), pi=(-38 + 14 * a, -30), pd=(16 + 14 * a, 6), lean=20)


def niega(t):
    o = _oscila(t, 1.5)
    return _p((-36, 26), (66, 158 + 20 * o), cab=8 * _oscila(t, 1.5, 1.2))


def limpia(t):
    o = _oscila(t, .8)
    return _p((40 + 12 * o, 62 + 14 * o), (62 + 14 * o, 40 + 18 * o), pi=(-20, -12), pd=(18 + 4 * o, 8), lean=13 + 4 * o, cab=6)


def frota(t):
    o = _oscila(t, 2.4)
    return _p((-40, 58 + 9 * o), (40, -58 + 9 * o), cab=5, lean=3)


def respira(t):
    k = .5 - .5 * cs(t * 2 * math.pi / 3.6)
    return _p((-24 - 74 * k, -18 - 118 * k), (24 + 74 * k, 18 + 118 * k), cab=-5 * k, salto=1.2 * k)


def revisa(t):
    o = _oscila(t, .45)
    return _p((-30, 24), (70 + 6 * o, 118 + 10 * o), lean=9 + 3 * o, cab=6 + 5 * o)


def escucha(t):
    o = _oscila(t, .5)
    return _p((-24, -8), (78, 171 + 2 * o), lean=11 + 2 * o, cab=13 + 3 * o)


def anota(t):
    o = _oscila(t, 3)
    return _p((30, 86 + 9 * o), (34, 104), cab=9)


def lee(t):
    o = _oscila(t, .4)
    return _p((24, 96), (40, 112), cab=8 + 4 * o)


def martilla(t):
    k = (t * 1.35) % 1
    a = 152 - 14 * k / .65 if k < .65 else 138 - 76 * (k - .65) / .35 if k < .85 else 74 + 78 * (k - .85) / .15
    return _p((-20, 30), (74, a), lean=5, cab=4)


def bebe(t):
    o = _oscila(t, .5)
    return _p((-24, -12), (62, 196 + 4 * o), cab=-9 - 3 * o)


def suda(t):
    o = _oscila(t, 1.1)
    return _p((-18, -10), (80, 178 + 11 * o), pi=(-12, -8), pd=(12, 8), lean=5, cab=7)


def duele(t):
    o = _oscila(t, 1.3)
    return _p((-46, 40 + 3 * o), (30, 12), pi=(-16, -4), pd=(22, -6), lean=24 + 2 * o, cab=10 + 3 * o)


def duele_cabeza(t):
    o = _oscila(t, 1.1)
    return _p((-112 + 2 * o, -196), (112 - 2 * o, 196), pi=(-12, -4), pd=(16, 2), lean=5 + 2 * o, cab=9 + 4 * o)


def duele_pecho(t):
    o = _oscila(t, 1.3)
    return _p((-34, 20 + 3 * o), (48, 262 + 4 * o), pi=(-16, -2), pd=(24, -6), lean=13 + 2 * o, cab=10 + 2 * o)


def duele_barriga(t):
    o = _oscila(t, 1.2)
    return _p((-38, 62 + 3 * o), (52, -58 - 3 * o), pi=(-8, -14), pd=(28, -10), lean=20 + 3 * o, cab=12 + 2 * o)


def duele_brazo(t):
    o = _oscila(t, 1.3)
    return _p((-22, 104 + 4 * o), (26, 16), pi=(-10, -2), pd=(14, 2), lean=4, cab=10 + 3 * o)


def duele_mano(t):
    o = _oscila(t, 2.2)
    return _p((30, 92 + 5 * o), (64, 104 + 6 * o), pi=(-12, -4), pd=(16, 2), lean=9 + 2 * o, cab=12)


def vacunan(t):
    return _p((-24, 14), (24, 30), pi=(74, 0), pd=(86, 4), cab=-6 + 3 * _oscila(t, .5))


def pone_vacuna(t):
    return _p((-22, 30), (50, 84 + 5 * _oscila(t, .5)), lean=7, cab=8)


def estira(t):
    o = _oscila(t, .42)
    return _p((-76 - 24 * o, -160 + 6 * o), (76 - 24 * o, 160 + 6 * o), lean=17 * o, cab=9 * o)


def bosteza(t):
    k = .5 - .5 * cs(t * 2 * math.pi / 3)
    return _p((-50 - 36 * k, -110 - 48 * k), (56, 206), lean=-4 * k, cab=-10 * k)


def manipula(t):
    o = _oscila(t, 1.7)
    return _p((26, 82 - 10 * o), (52, 92 + 18 * o), lean=7, cab=7)


def pide_ayuda(t):
    o = _oscila(t, 1.5)
    return _p((-86 + 8 * o, -154 + 20 * o), (86 + 8 * o, 154 + 20 * o), cab=4 * o, salto=2.5 * abs(o))


def conversa(t):
    a, b = _oscila(t, .9), _oscila(t, .6, 1)
    return _p((-34, 40), (54 + 16 * b, 96 + 26 * a), lean=4 + 2 * b, cab=6 * a)


def cuenta_dinero(t):
    o = _oscila(t, 2)
    return _p((26, 84 + 12 * o), (44, 100), cab=7)


def corazon(t):
    k = abs(_oscila(t, .6))
    return _p((-44, 74 - 3 * k), (44, -74 + 3 * k), cab=6, lean=1)


def maneja(t):
    o = _oscila(t, .5)
    return _p((40, 82 + 5 * o), (48, 88 - 5 * o), pi=(74, 20), pd=(84, 26), lean=-3, cab=2 * o)


def cocina(t):
    o = _oscila(t, .64)
    return _p((-26, 10), (66 + 5 * o, 92 + 12 * o), lean=6, cab=7)


def lava(t):
    o = _oscila(t, 2)
    return _p((44 + 3 * o, 84 - 7 * o), (52 - 3 * o, 80 + 7 * o), lean=7, cab=9)


def duerme_cama(t):
    return duerme(t)


def abre_ventana(t):
    k = suave(t % 1000 / 1)
    o = _oscila(t, .3)
    return _p((-38 - 16 * o, -60 - 30 * o), (84 + 6 * o, 112 + 8 * o), lean=4, cab=-4)


def sale(t):
    return camina(t, 1.05)


def escaleras(t):
    return camina(t, 1.45)


def medico(t):
    return _p((-20, 20), (22, 40), pi=(74, 0), pd=(86, 4), cab=3 * _oscila(t, .4))


def ausculta(t):
    o = _oscila(t, .5)
    return _p((-28, 30), (58, 88 + 3 * o), lean=7, cab=7)


def abraza(t):
    o = _oscila(t, .45)
    return _p((40, 76 + 4 * o), (84, 96 + 4 * o), lean=6 + 2 * o, cab=7)


def come(t):
    k = .5 - .5 * cs(t * 2 * math.pi / 2)
    return _p((30, 70), (60, 70 + 138 * k), pi=(74, 0), pd=(88, 4), cab=6 - 6 * k, lean=3)


def computador(t):
    return escribe(t)


def nada(t):
    a = t * 2.6
    return _p((100 + 70 * s(a), 100 + 70 * s(a - .6)), (100 + 70 * s(a + 3.14), 100 + 70 * s(a + 2.5)), pi=(-56 + 9 * s(t * 7), -62), pd=(-50 - 9 * s(t * 7), -58), lean=52, cab=-34)


def presenta(t):
    o = _oscila(t, .4)
    return _p((-30, 24), (80 + 10 * o, 104 + 14 * o), lean=2, cab=5)


def nevera(t):
    o = _oscila(t, .4)
    return _p((-22, -10), (74 + 6 * o, 96 + 6 * o), lean=7 + 2 * o, cab=6)


POSES = dict(maneja=maneja, cocina=cocina, lava=lava, duerme_cama=duerme_cama, abre_ventana=abre_ventana, sale=sale, escaleras=escaleras, medico=medico, ausculta=ausculta,
             abraza=abraza, come=come, computador=computador, nada=nada, presenta=presenta, nevera=nevera, niega=niega, limpia=limpia, frota=frota, respira=respira, revisa=revisa, escucha=escucha, anota=anota, lee=lee, martilla=martilla, bebe=bebe,
             suda=suda, duele=duele, duele_cabeza=duele_cabeza, duele_pecho=duele_pecho, duele_barriga=duele_barriga, duele_brazo=duele_brazo, duele_mano=duele_mano, vacunan=vacunan, pone_vacuna=pone_vacuna, estira=estira, bosteza=bosteza, manipula=manipula, pide_ayuda=pide_ayuda, conversa=conversa, cuenta_dinero=cuenta_dinero,
             corazon=corazon, cae=cae, trepa=trepa, escribe=escribe, levanta_mal=levanta_mal, levanta_bien=levanta_bien, resbala=resbala, telefono=telefono, empuja=empuja,
             quieto=quieto, explica=explica, senala=senala, senala_arriba=senala_arriba, piensa=piensa, saluda=saluda,
             celebra=celebra, triste=triste, asustado=asustado, duda=duda, camina=camina, corre=corre, baila=baila,
             agachado=agachado, sentado=sentado, duerme=duerme, carga=carga, patea=patea, brazos_cruzados=brazos_cruzados)
EMOCIONES = ("feliz", "triste", "sorpresa", "serio", "enojado", "preocupado")
ACCESORIOS = ("casco", "chaleco", "arnes", "mascarilla", "gafas", "guantes", "orejeras", "bata", "corbata")
EMOCION_DE = dict(cae="sorpresa", resbala="sorpresa", levanta_mal="preocupado", triste="triste", asustado="sorpresa", agachado="preocupado", duda="serio", piensa="serio", brazos_cruzados="enojado")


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

    def __init__(self, guion, estilo=0, semilla=0.0, accesorios=()):
        self.acc = set(accesorios)
        self.mirada = None
        self.en_mano = None
        self._desde = 0
        self.guion = sorted(guion, key=lambda g: g[0])
        self.estilo = estilo
        self.semilla = semilla

    # cada parte del cuerpo arranca un poco después que la anterior: cadera, torso, brazos, antebrazos, cabeza
    RETRASO = (.05, .12, .05, .12, 0, .02, 0, .02, 0, .09, 0, 0)
    DURA = .52

    def _estado(self, t):
        g = self.guion
        i = 0
        while i + 1 < len(g) and g[i + 1][0] <= t:
            i += 1
        t0, pose, emo = g[i]
        self._desde = t0 if i else 0
        ts = t + self.semilla
        v = list(POSES[pose](ts))
        # inercia: la cabeza y los antebrazos siguen al cuerpo con un leve retraso
        atras = POSES[pose](ts - .07)
        for n in (1, 3, 9):
            v[n] += (atras[n] - v[n]) * .55
        if i and t - t0 < self.DURA * 1.45 + .2:
            ant = POSES[g[i - 1][1]](ts)
            ref1, ref2 = POSES[g[i - 1][1]](t0 + self.semilla), POSES[pose](t0 + self.semilla)
            for n, r in enumerate(self.RETRASO):
                dif = v[n] - ant[n]
                base = ref2[n] - ref1[n]
                if n < 4:  # los brazos giran por el camino más corto, decidido una sola vez
                    corto = (base + 180) % 360 - 180
                    dif, base = dif + corto - base, corto
                k = max(0, min(1, (t - t0 - r) / (self.DURA * (1 + max(0, abs(base) - 70) / 260))))
                # toma impulso, llega, se pasa un poquito y se asienta
                e = k * k * k * (k * (6 * k - 15) + 10)
                e += .055 * math.sin(k * math.pi * 2) * (1 - k) * (-1 if k < .25 else 1) + .05 * math.sin(k * math.pi) * k
                v[n] = ant[n] + dif * e
        # respiración y peso: nunca queda congelado
        v[8] += .7 * s(ts * 1.9)
        v[9] += .9 * s(ts * 1.3 + 1)
        return v, pose, emo

    def pintar(self, c, x, suelo, alto, t, boca=0.0, mira=1, objeto=None, sombra=True):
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
        if sombra:
            c.drawOval(skia.Rect.MakeXYWH(-17 * e, -2.0 * e, 34 * e, 4.4 * e), _pinta(1, 0x20000000, True))
        c.scale(e * mira, e)
        c.translate(0, -base - salto)
        c.rotate(giro)
        w = 1.75
        tinta = _pinta(w)
        if pose in ("sentado", "escribe", "medico", "vacunan", "come", "computador"):
            c.drawPath(_linea([(-9, 1.6), (13, 1.6)]), _pinta(2.4, 0xFF8A5A34))
            c.drawPath(_linea([(-7, 2), (-9, base - 1)]), _pinta(1.8, 0xFF8A5A34))
            c.drawPath(_linea([(11, 2), (13, base - 1)]), _pinta(1.8, 0xFF8A5A34))
        # piernas y torso
        for pierna in (pi, pd):
            c.drawPath(_miembro(*pierna), tinta)
        c.drawPath(_miembro((0, 0), (cuello[0] * .5 - lean * .06 + .5, cuello[1] * .5), cuello), tinta)
        self._ropa(c, cuello, hombro)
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
        self._cabeza(c, 0, -RY + .4, t, emo, boca, pose in ("duerme", "duerme_cama"), w)
        c.restore()
        if pose in ("piensa", "niega", "escucha", "bebe", "suda", "telefono", "bosteza", "pide_ayuda", "respira", "estira", "martilla", "celebra", "saluda", "carga", "senala_arriba", "asustado", "baila", "agachado"):
            self._brazos(c, bi, bd, tinta)
        from .actuacion import EN_MANO
        if pose in EN_MANO:  # el objeto con el que actúa
            n, lado, dx, dy, gi = EN_MANO[pose]
            n = self.en_mano(pose, t, n) if self.en_mano else n
            h = buscar(n) if n else None
            if h:
                m = bd[2]
                k = suave((t - self._desde) / .25) if self._desde else 1
                if pose == "martilla":
                    gi = 150 - rf - 6
                dibujo(h).pintar(c, m[0] + dx, m[1] + dy, lado * max(.05, k), 1, gi)
        elif objeto is not None:
            m = bd[2]
            objeto.pintar(c, m[0] + 2, m[1] - 8, 26, 1, 0)
        if pose == "suda":
            for i in range(2):
                q = (t * 1.1 + i * .5) % 1
                c.drawOval(skia.Rect.MakeXYWH(cuello[0] + 17 + 7 * q, cuello[1] - 22 + 24 * q, 3.2, 4.8), _pinta(1, 0xFF5BB8F5, True))
        elif pose == "duele":
            for i in range(4):
                a = math.radians(150 + i * 26)
                r = 7 + 1.5 * s(t * 11)
                c.drawPath(_linea([(r * cs(a) + 2, r * s(a) - 9), ((r + 6) * cs(a) + 2, (r + 6) * s(a) - 9)]), _pinta(1.9, 0xFFE5402F))
        elif pose.startswith("duele_"):
            ox, oy, a0 = {"duele_cabeza": (cuello[0] + 2, cuello[1] - RY * 2 - 3, 215), "duele_pecho": (hombro[0] - 1, hombro[1] + 6, 145), "duele_barriga": (4, -9, 140),
                          "duele_brazo": (bd[1][0], bd[1][1], -40), "duele_mano": (bd[2][0], bd[2][1], -75)}[pose]
            for i in range(4):
                a = math.radians(a0 + i * 26)
                r = 7 + 1.5 * s(t * 11)
                c.drawPath(_linea([(r * cs(a) + ox, r * s(a) + oy), ((r + 6) * cs(a) + ox, (r + 6) * s(a) + oy)]), _pinta(1.9, 0xFFE5402F))
        elif pose == "respira":
            q = (t / 3.6) % 1
            for i in range(3):
                x = 24 + 16 * (q if q < .5 else 1 - q) + i * 3
                c.drawPath(_curva((x, cuello[1] - 14 + i * 5), (x + 5, cuello[1] - 17 + i * 5), (x + 10, cuello[1] - 14 + i * 5)), _pinta(1.3, 0xFF7FBCE0))
        elif pose == "conversa":
            for i in range(3):
                c.drawPath(_curva((23 + i * 5, cuello[1] - 15 - i * 2.4), (26 + i * 5.4, cuello[1] - 10), (23 + i * 5, cuello[1] - 5 + i * 2.4)), _pinta(1.3, (int(200 * (.5 + .5 * s(t * 9 - i))) << 24) | 0x333333))
        c.restore()

    def _ropa(self, c, cu, ho):
        """Ropa y equipo de protección sobre el torso; va de los hombros a la cadera."""
        if not self.acc & {"chaleco", "arnes", "bata", "corbata"}:
            return
        c.save()
        c.rotate(math.degrees(math.atan2(cu[0], -cu[1])))
        h = ho[1] / (cs(math.atan2(cu[0], -cu[1])) or 1)

        def forma(pts, color, borde=1.1):
            p = _linea(pts)
            p.close()
            c.drawPath(p, _pinta(1, color, True))
            c.drawPath(p, _pinta(borde))
        if "bata" in self.acc:
            forma([(-6.5, h - 1), (6.5, h - 1), (9.5, 11), (-9.5, 11)], 0xFFFFFFFF)
            c.drawPath(_linea([(0, h), (0, 11)]), _pinta(.9))
        if "chaleco" in self.acc:
            forma([(-6.6, h - 1.5), (6.6, h - 1.5), (7.6, 1), (-7.6, 1)], 0xFFFF8A3D)
            c.drawPath(_linea([(0, h - 1), (0, 1)]), _pinta(.9))
            c.drawPath(_linea([(-6.6, h * .42), (6.6, h * .42)]), _pinta(2.6, 0xFFE9F56A))
            c.drawPath(_linea([(-3.8, h - 1), (-4.4, 0)]), _pinta(1.7, 0xFFE9F56A))
            c.drawPath(_linea([(3.8, h - 1), (4.4, 0)]), _pinta(1.7, 0xFFE9F56A))
        if "corbata" in self.acc:
            forma([(-1.6, h - 1), (1.6, h - 1), (1, h + 3)], 0xFFD6453D, .6)
            forma([(-1, h + 3), (1, h + 3), (2.3, h * .3), (0, h * .16), (-2.3, h * .3)], 0xFFD6453D, .8)
        if "arnes" in self.acc:
            az = 0xFF2F6FDE
            for x in (-1, 1):
                c.drawPath(_linea([(5.6 * x, h - 1.5), (-4.6 * x, -1), (-7 * x, 9)]), _pinta(2.3, az))
            c.drawPath(_linea([(-6, -1), (6, -1)]), _pinta(2.6, az))
            c.drawCircle(0, h * .52, 2, _pinta(1.2, 0xFF8B8F98))
        c.restore()

    @staticmethod
    def _casco(c):
        p = skia.Path()
        p.moveTo(-17.5, -6.2)
        p.cubicTo(-17, -23, 17, -24.5, 17.5, -7.4)
        p.close()
        c.drawPath(p, _pinta(1, 0xFFFFC928, True))
        c.drawPath(p, _pinta(1.5))
        c.drawPath(_linea([(-19.5, -5.9), (22.5, -7.6)]), _pinta(3.6))
        c.drawPath(_linea([(-19.2, -5.9), (22.2, -7.6)]), _pinta(1.7, 0xFFFFC928))
        c.drawPath(_curva((-3, -19), (0, -21.5), (4, -19.4)), _pinta(1.2))

    def _brazos(self, c, bi, bd, tinta):
        for b in (bi, bd):
            if "bata" in self.acc:
                c.drawPath(_miembro(*b), _pinta(5.2))
                c.drawPath(_miembro(*b), _pinta(3.4, 0xFFFFFFFF))
            c.drawPath(_miembro(*b), tinta)
            if "guantes" in self.acc:
                c.drawCircle(b[2][0], b[2][1], 3.3, _pinta(1, 0xFFF2A33A, True))
                c.drawCircle(b[2][0], b[2][1], 3.3, _pinta(1))
            else:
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
        cerrado = dormido or ciclo < .10 or 1.9 < ciclo < 1.98 or (self._desde and 0 <= t - self._desde < .11)
        mx, my = self.mirada(t) if self.mirada else (0, 0)
        ojos = ((-3.4 + mx, -3.0 + my), (6.6 + mx, -3.6 + my))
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
        if boca > .05:
            h = .7 + 5.2 * min(1, boca) ** .8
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
        if "gafas" in self.acc:
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-9.5, -8, 12.5, .6), 4, 4)
            c.drawRRect(r, _pinta(1, 0x5588CCFF, True))
            c.drawRRect(r, _pinta(1.3))
            c.drawPath(_linea([(-9.5, -4), (-18, -4.5)]), _pinta(1.3))
        if "mascarilla" in self.acc:
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-7, 1.4, 10.4, 12), 4, 4)
            c.drawRRect(r, _pinta(1, 0xFFBFE6F5, True))
            c.drawRRect(r, _pinta(1.1))
            c.drawPath(_linea([(-7, 4), (-17.5, 0)]), _pinta(.9))
            c.drawPath(_linea([(10.4, 4), (18, 0)]), _pinta(.9))
        if "casco" in self.acc:
            self._casco(c)
        if "orejeras" in self.acc:
            c.drawPath(_curva((-19, -2), (0, -34), (19, -3)), _pinta(2))
            for x in (-19, 19):
                o = skia.Rect.MakeXYWH(x - 3.6, -6, 7.2, 11)
                c.drawOval(o, _pinta(1, 0xFFE5533D, True))
                c.drawOval(o, _pinta(1.2))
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
