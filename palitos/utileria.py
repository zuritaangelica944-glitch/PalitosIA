"""Acciones completas: lo que rodea al muñeco cuando maneja, cocina, se lava, duerme, sale por la puerta…

Todo se mide en u = alto/100. Cada acción tiene una parte detrás y otra delante del personaje.
"""
import math
import re

import skia

from .dibujos import buscar, dibujo
from .muneco import Muneco, TINTA, _curva, _linea, _pinta, suave
from .palabras import _norm

sin, cos = math.sin, math.cos


def _r(c, x, y, w, h, color, radio=0.0, borde=1.3, linea=TINTA):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), radio, radio)
    c.drawRRect(r, _pinta(1, color, True))
    if borde:
        c.drawRRect(r, _pinta(borde, linea))


def _l(c, pts, w=1.5, color=TINTA):
    c.drawPath(_linea(pts), _pinta(w, color))


def _poli(c, pts, color, borde=1.5):
    p = _linea(pts)
    p.close()
    c.drawPath(p, _pinta(1, color, True))
    if borde:
        c.drawPath(p, _pinta(borde))


def _ico(c, n, x, y, l, t=0.0, k=1.0):
    h = buscar(n)
    if h:
        dibujo(h).vivo(c, x, y, l, 2, t) if k >= 1 else dibujo(h).pintar(c, x, y, l, k)


# ------------------------------------------------------------------ partes de cada acción
def maneja_d(c, t):
    for i in range(5):  # la vía pasa
        x = 130 - (t * 120 + i * 60) % 300
        _l(c, [(x, 5), (x + 26, 5)], 2.4, 0xFFFFFFFF)
    for i in range(4):
        x = 110 - (t * 190 + i * 71) % 250
        _l(c, [(x, -70 - i * 11), (x + 20, -70 - i * 11)], 1.2, 0x88667788)
    b = .7 * sin(t * 16)
    _poli(c, [(-46, -44 + b), (-32, -82 + b), (24, -82 + b), (44, -44 + b)], 0xFFDDF1FB)


def maneja_f(c, t):
    b = .7 * sin(t * 16)
    _l(c, [(-46, -44 + b), (-32, -82 + b), (24, -82 + b), (44, -44 + b)], 3, 0xFFD6453D)
    _l(c, [(-27, -82 + b), (-30, -44 + b)], 2.4, 0xFFD6453D)
    c.drawOval(skia.Rect.MakeXYWH(17, -53 + b, 6, 15), _pinta(2, 0xFF333333))
    p = skia.Path()
    p.moveTo(-74, -14 + b)
    p.lineTo(-74, -38 + b)
    p.quadTo(-72, -45 + b, -60, -45 + b)
    p.lineTo(46, -45 + b)
    p.quadTo(74, -42 + b, 78, -28 + b)
    p.lineTo(78, -14 + b)
    p.close()
    c.drawPath(p, _pinta(1, 0xFFE5554B, True))
    c.drawPath(p, _pinta(1.7))
    _l(c, [(-10, -44 + b), (-10, -17 + b)], 1.1)
    _l(c, [(-4, -35 + b), (3, -35 + b)], 2)
    c.drawOval(skia.Rect.MakeXYWH(70, -33 + b, 8, 8), _pinta(1, 0xFFFFE77A, True))
    for x in (-44, 46):
        c.drawCircle(x, -10, 12.5, _pinta(1, 0xFF333840, True))
        c.drawCircle(x, -10, 6, _pinta(1, 0xFFD5D9DF, True))
        for i in range(3):
            a = t * 14 + i * 2.09
            _l(c, [(x, -10), (x + 5.6 * cos(a), -10 + 5.6 * sin(a))], 1, 0xFF555B66)


def cocina_d(c, t):
    _r(c, 17, -37, 50, 37, 0xFFE9EDF0, 2)
    _r(c, 23, -27, 38, 20, 0xFF3A4048, 2)
    for i in range(3):
        c.drawCircle(27 + i * 7, -32, 1.6, _pinta(1, 0xFF555B66, True))
    for i in range(5):
        h = 4 + 1.6 * sin(t * 17 + i * 2)
        _poli(c, [(31 + i * 5, -37), (33.5 + i * 5, -37 - h), (36 + i * 5, -37)], 0xFF4AA3F0, 0)


def cocina_f(c, t):
    a = 5.5 * sin(t * 4)
    _l(c, [(36 + a * .5, -66), (43 + a, -50)], 2, 0xFF9A6A3F)
    _r(c, 29, -56, 28, 16, 0xFF9AA3AD, 2.5)
    _l(c, [(25, -51), (29, -51)], 2.6)
    _l(c, [(57, -51), (61, -51)], 2.6)
    for i in range(3):
        q = (t * .55 + i / 3) % 1
        c.drawPath(_curva((36 + i * 7, -60 - q * 24), (41 + i * 7, -65 - q * 24), (36 + i * 7, -71 - q * 24)), _pinta(1.8, (int(190 * (1 - q)) << 24) | 0x888888))


def lava_d(c, t):
    _r(c, 31, -38, 9, 38, 0xFFF1F5F7, 1)
    _l(c, [(46, -46), (46, -64), (34, -64), (34, -58)], 3, 0xFF9FB1B8)
    _r(c, 15, -46, 40, 10, 0xFFFFFFFF, 4)


def lava_f(c, t):
    c.drawRect(skia.Rect.MakeXYWH(32.6, -58, 2.8, 13), _pinta(1, 0xFF6CC7F0, True))
    for i in range(7):
        q = (t * .6 + i / 7) % 1
        x = 27 + 15 * sin(i * 2.4 + t)
        c.drawCircle(x, -48 - q * 26, 1.6 + (i % 3) * .9, _pinta(.7, (int(230 * (1 - q)) << 24) | 0x4B9CC8))
    for i in range(4):
        q = (t * 2.3 + i / 4) % 1
        c.drawCircle(34 + (i - 1.5) * 7 * q, -46 - 7 * sin(q * 3.14), .9, _pinta(1, 0xFF6CC7F0, True))


def cama_d(c, t):
    _r(c, -66, -52, 7, 52, 0xFFB98A5E, 2)
    _r(c, -61, -20, 128, 9, 0xFFFFFFFF, 3)
    _r(c, -61, -12, 128, 7, 0xFFB98A5E, 1)
    for x in (-56, 60):
        _l(c, [(x, -5), (x, 0)], 3.4, 0xFFB98A5E)
    _r(c, -58, -31, 27, 12, 0xFFEAF3FB, 5)


def cama_f(c, t):
    h = 1.5 * sin(t * 1.5)
    p = skia.Path()
    p.moveTo(-17, -18)
    p.cubicTo(-15, -44 - h, 14, -43 - h, 68, -40)
    p.lineTo(68, -11)
    p.lineTo(-20, -11)
    p.close()
    c.drawPath(p, _pinta(1, 0xFF8FB8EA, True))
    c.drawPath(p, _pinta(1.5))
    f = skia.Font(skia.Typeface.MakeFromFile(str(__import__("palitos.dibujos", fromlist=["x"]).RECURSOS / "PatrickHand.ttf")), 15)
    for i in range(3):
        q = (t * .4 + i / 3) % 1
        f.setSize(9 + 10 * q)
        c.drawString("z", -40 + 20 * q + 4 * sin(t * 2 + i), -44 - q * 42, f, skia.Paint(AntiAlias=True, Color=(int(255 * sin(q * 3.14)) << 24) | 0x3A4F8A))


def ventana_d(c, t):
    k = suave(t / .9)
    _r(c, 27, -98, 44, 50, 0xFFBFE7FB, 1, 2.6, 0xFFB98A5E)
    c.drawCircle(60, -87, 5, _pinta(1, 0xFFFFD95A, True))
    for s0, x in ((1, 27), (-1, 71)):  # hojas que se abren
        w = 22 * (1 - k) + 4
        _poli(c, [(x, -98), (x + s0 * w, -98 + 5 * k), (x + s0 * w, -48 + 5 * k), (x, -48)], 0xCCE9F7FD, 1.6)
    for i in range(4):
        q = (t * .6 + i / 4) % 1
        x, y = 30 - 74 * q, -88 + i * 10
        c.drawPath(_curva((x + 15, y), (x + 7, y - 4 * sin(t * 3 + i)), (x, y)), _pinta(1.5, (int(230 * k * sin(q * 3.14)) << 24) | 0x5FA9D0))


def puerta_d(c, t):
    k = suave(t / .5)
    _r(c, 35, -96, 38, 96, 0xFFD9F3FF, 1, 2.6, 0xFF6B4A2E)
    c.drawRect(skia.Rect.MakeXYWH(37, -26, 34, 25), _pinta(1, 0xFFA9D58C, True))
    c.drawCircle(63, -80, 5, _pinta(1, 0xFFFFD95A, True))
    w = 36 * (1 - k) + 7 * k
    _poli(c, [(73, -96), (73 - w, -96 + 7 * k), (73 - w, 4 * k), (73, 0)], 0xFFB98A5E)
    _r(c, 40, -110, 28, 11, 0xFF2EA35A, 2)
    for i in range(2):
        _l(c, [(46 + i * 8, -107.5), (50 + i * 8, -104.5), (46 + i * 8, -101.5)], 1.5, 0xFFFFFFFF)


def escalera_d(c, t):
    pts = [(-78, 0)]
    for i in range(6):
        x, y = -78 + i * 22, -45 + i * 9
        pts += [(x, y), (x + 22, y)]
    _poli(c, pts + [(54, 0)], 0xFFD8D3C7)
    for i in range(6):
        x = -74 + i * 22
        _l(c, [(x + 7, -45 + i * 9), (x + 7, -79 + i * 9)], 1.1, 0xFF8B8F98)
    _l(c, [(-69, -79), (47, -32)], 2.6, 0xFF8B8F98)


def medico_d(c, t):
    Muneco([(0, "ausculta", "feliz")], 3, .4, {"bata"}).pintar(c, 44, 0, 100, t, 0, -1)


def medico_f(c, t):
    p = _curva((31, -62), (22, -40 + 1.5 * sin(t * 3)), (10, -49))
    c.drawPath(p, _pinta(1.5, 0xFF3A4048))
    c.drawCircle(9, -49, 2.8, _pinta(1, 0xFFB9C0C8, True))
    c.drawCircle(9, -49, 2.8, _pinta(1))
    b = 1 + .15 * max(0, sin(t * 7)) ** 3
    _ico(c, "red heart", -35, -72, 15 * b)


def vacunan_d(c, t):
    Muneco([(0, "pone_vacuna", "feliz")], 3, .4, {"bata"}).pintar(c, 44, 0, 100, t, 0, -1)


def vacunan_f(c, t):
    k = suave((t - .4) / .6)
    x = 15 - 5 * k  # la jeringa entra despacio
    _l(c, [(x - 3, -46), (x + 3, -46)], 1)
    _r(c, x + 3, -48, 11, 4, 0xFFEAF6FC, .8, 1)
    _r(c, x + 3.6, -47.4, 9.5 * (1 - .75 * suave((t - 1) / 1.4)), 2.8, 0xFF5BB8F5, .4, 0)
    _l(c, [(x + 14, -46), (x + 18, -46)], 1.3)
    _l(c, [(x + 18, -48.4), (x + 18, -43.6)], 1.5)
    k = suave((t - 2.4) / .5)
    if k:
        _ico(c, "shield", -45, -80, 19 * k * (1 + .06 * sin(t * 5)))


def abraza_d(c, t):
    Muneco([(0, "abraza", "feliz")], 1, .5).pintar(c, 27, 0, 93, t, 0, -1)


def abraza_f(c, t):
    for i in range(4):
        q = (t * .45 + i / 4) % 1
        h = buscar("red heart")
        if h and q < .95:
            c.saveLayerAlpha(None, int(255 * sin(q * 3.14)))
            dibujo(h).pintar(c, 13 + 18 * sin(i * 2 + t), -98 - 34 * q, 9 + 5 * (i % 2))
            c.restore()


def come_d(c, t):
    pass


def come_f(c, t):
    _r(c, 9, -35, 58, 4, 0xFFC99B6B, 1)
    for x in (14, 62):
        _l(c, [(x, -31), (x, 0)], 2.4, 0xFFC99B6B)
    c.drawOval(skia.Rect.MakeXYWH(22, -40, 27, 6), _pinta(1, 0xFFFFFFFF, True))
    c.drawOval(skia.Rect.MakeXYWH(22, -40, 27, 6), _pinta(1.2))
    _ico(c, "leafy green", 31, -42, 11)
    _ico(c, "poultry leg", 41, -43, 12)
    _ico(c, "glass of milk", 58, -42, 14)


def computador_f(c, t):
    _r(c, 14, -37, 56, 4, 0xFFB98A5E, 1)
    for x in (20, 64):
        _l(c, [(x, -33), (x, 0)], 2.2)
    _poli(c, [(34, -37), (52, -37), (59, -60), (41, -60)], 0xFF454C57)
    _poli(c, [(37, -39.5), (51, -39.5), (56.4, -57.5), (42.6, -57.5)], 0xFFCDEBFA, .6)
    for i in range(4):
        w = (3 + (i * 5) % 7) * min(1, max(0, (t * 1.1 - i * .5) % 3.2))
        _l(c, [(44.6 - i * 1.2, -54 + i * 3.8), (44.6 - i * 1.2 + min(w, 8.5), -54 + i * 3.8)], 1, 0xFF2F6FDE)
    _l(c, [(28, -37.5), (36, -37.5)], 1.6, 0xFF454C57)


def nada_d(c, t):
    c.drawRect(skia.Rect.MakeXYWH(-130, -34, 260, 40), _pinta(1, 0xFF6CC7EA, True))


def nada_f(c, t):
    p = skia.Path()
    p.moveTo(-130, 8)
    p.lineTo(-130, -33)
    for i in range(27):
        x = -130 + i * 10
        p.lineTo(x, -33 + 2.6 * sin(i * .8 + t * 3))
    p.lineTo(130, 8)
    p.close()
    c.drawPath(p, _pinta(1, 0xC84DB2DC, True))
    for j in range(2):
        q = skia.Path()
        for i in range(27):
            (q.moveTo if i == 0 else q.lineTo)(-130 + i * 10, -24 + j * 11 + 2 * sin(i * .9 + t * 2.6 + j * 2))
        c.drawPath(q, _pinta(1.4, 0xCCFFFFFF))


def pizarra_d(c, t):
    _l(c, [(36, -36), (30, 0)], 2)
    _l(c, [(74, -36), (80, 0)], 2)
    _r(c, 27, -99, 57, 62, 0xFFFFFFFF, 2, 2.4)
    for i in range(4):
        k = suave((t - .3 - i * .22) / .45)
        h = (10 + 9 * i) * k
        if h > .5:
            _r(c, 34 + i * 11, -43 - h, 8, h, (0xFFFFD24D, 0xFFFFA48F, 0xFF8FD3F7, 0xFFA5DE9B)[i], .6, 1)
    k = suave((t - 1.2) / .7)
    if k > 0:
        pts = [(36, -60), (48, -69), (59, -74), (74, -91)]
        pt = _pinta(2, 0xFFE5402F)
        if k < 1:
            pt.setPathEffect(skia.TrimPathEffect.Make(0, max(.01, k)))
        c.drawPath(_linea(pts), pt)


def cinta_d(c, t):  # caminadora / ejercicio al aire
    pass


def nevera_d(c, t):
    k = suave(t / .8)
    _r(c, 26, -96, 40, 96, 0xFFEFF4F7, 3)
    _r(c, 30, -92, 32, 88, 0xFFD7F0FB, 1, .8)
    for y in (-68, -44, -22):
        _l(c, [(30, y), (62, y)], 1.1, 0xFF9FB1B8)
    for n, x, y in (("glass of milk", 38, -76), ("cheese wedge", 52, -74), ("leafy green", 38, -52), ("egg", 53, -50), ("red apple", 45, -30)):
        _ico(c, n, x, y, 13)
    w = 40 * (1 - k) + 9 * k
    _poli(c, [(66, -96), (66 - w + 52 * 0, -96 - 4 * k), (66 - w, 4 * k), (66, 0)] if k < .5 else [(66, -96), (66 + 26 * k, -100), (66 + 26 * k, 5), (66, 0)], 0xFFDCE5EA)
    for i in range(3):
        q = (t * .5 + i / 3) % 1
        c.drawPath(_curva((28 - 12 * q, -70 + i * 18), (22 - 12 * q, -66 + i * 18), (16 - 12 * q, -70 + i * 18)), _pinta(1.3, (int(190 * k * sin(q * 3.14)) << 24) | 0x7FC4E8))


# acción: (detrás, delante, dx, dy, escala del muñeco)
UTILERIA = {"maneja": (maneja_d, maneja_f, -5, -14, .80), "cocina": (cocina_d, cocina_f, -6, 0, 1), "lava": (lava_d, lava_f, -4, 0, 1), "duerme_cama": (cama_d, cama_f, 24, -15, .92),
            "abre_ventana": (ventana_d, None, -8, 0, 1), "sale": (puerta_d, None, 0, 0, 1), "escaleras": (escalera_d, None, 0, 0, .82), "medico": (medico_d, medico_f, -14, 0, 1),
            "vacunan": (vacunan_d, vacunan_f, -14, 0, 1),
            "abraza": (abraza_d, abraza_f, -6, 0, 1), "come": (None, come_f, -12, 0, 1), "computador": (None, computador_f, -8, 0, 1), "nada": (nada_d, nada_f, 0, -8, .95),
            "presenta": (pizarra_d, None, -16, 0, 1), "nevera": (nevera_d, None, -10, 0, 1)}


def despedir(c, m, pose, x, suelo, alto, t, tp, boca, W, objeto=None):
    """La acción ya terminó: lo que la rodeaba se encoge y el muñeco vuelve a su puesto sin saltar."""
    d, f, dx, dy, esc = UTILERIA[pose]
    u = alto / 100
    x0 = min(max(x, 84 * u), W - 84 * u)
    k = suave(tp / .35)

    def capa(fn):
        if fn and k < .97:
            c.save()
            c.translate(x0, suelo)
            c.scale(u * (1 - k), u * (1 - k))
            fn(c, tp + 3)
            c.restore()
    capa(d)
    if pose in ("sale", "escaleras"):
        dx = dy = 0
    m.pintar(c, x0 + (x - x0) * k + dx * u * (1 - k), suelo + dy * u * (1 - k), alto * (esc + (1 - esc) * k), t, boca, objeto=objeto)
    capa(f)


def actuar_con(c, m, pose, x, suelo, alto, t, tp, boca, W):
    """Dibuja al muñeco `m` haciendo una acción completa. tp = tiempo desde que empezó la acción."""
    d, f, dx, dy, esc = UTILERIA[pose]
    u = alto / 100
    xb = x
    x = min(max(x, 84 * u), W - 84 * u)
    k = tp / .38
    e = suave(k)
    z = 1 + 2.2 * (min(1, k) - 1) ** 3 + 1.2 * (min(1, k) - 1) ** 2

    def capa(fn):
        if fn is None or k <= 0:
            return
        c.save()
        c.translate(x, suelo)
        c.scale(u * max(.01, z), u * max(.01, z))
        fn(c, tp)
        c.restore()
    capa(d)
    mx, my, alfa = xb + (x + dx * u - xb) * e, suelo + dy * u * e, 255
    esc = 1 + (esc - 1) * e
    if pose == "sale":
        q = suave((tp - .35) / 1.9)
        mx, esc = x + (-34 + 88 * q) * u, 1 - .18 * q
        alfa = int(255 * (1 - suave((tp - 2.0) / .35)))
    elif pose == "escaleras":
        q = (tp / 3.4) % 1
        mx, my = x + (-70 + 126 * q) * u, suelo - max(0, 45 - 9 * int((q * 126 + 4) / 22) - 9 * suave(((q * 126 + 4) % 22 / 22 - .55) / .45)) * u
    if alfa > 8:
        if alfa < 255:
            c.saveLayerAlpha(None, alfa)
        m.pintar(c, mx, my, alto * esc, t, 0 if pose == "duerme_cama" else boca, sombra=pose not in ("maneja", "duerme_cama", "nada", "escaleras"))
        if alfa < 255:
            c.restore()
    capa(f)


# ------------------------------------------------------------------ qué acción pide cada frase
REGLAS = [(re.compile(r), p) for r, p in [
    (r"\b(la vacuna les|ponte la vacuna|vacunarte|vacunate|vacunarse|los refuerzos|el refuerzo|cuando te vacunas)\b", "vacunan"),
    (r"\b(al volante|manejando|manejes|maneja|conduc\w+|arrancar|sesenta por hora|cincuenta por hora|el carro se detiene|el carro frena|acompanante|cinturon|ir atras|abrochad\w+|leer un mensaje|suena el celular|hablar manejando)\b", "maneja"),
    (r"\b(lavate las manos|lavarse|lavate|antes de comer o cocinar|jabon|frota al menos|bajo agua fresca|enjuaga|no te seques)\b", "lava"),
    (r"\b(a la nevera|de la nevera|descongel\w+)\b", "nevera"),
    (r"\b(olla|estufa|fogones|cocina bien|recalienta hasta|recalienta bien|agua hirviendo|antes de cocinar|parrilla)\b", "cocina"),
    (r"\b(duermes? mal|duerme bien|dormir|duermes|tu sueno|dormir bien|acuest\w+|para dormir|^descansa$)\b", "duerme_cama"),
    (r"\b(ventilas?|ventana\w*|aire fresco|rejillas)\b", "abre_ventana"),
    (r"\b(ruta de evacuacion|sal de ahi|sal al aire|sal del sol|salgan y|sal por|evacu\w+|sal de inmediato)\b", "sale"),
    (r"\b(escaleras?)\b", "escaleras"),
    (r"\b(al medico|un medico|tu medico|ayuda medica|apoyo medico|urgencias|consulta si|los medicos|ayuda profesional|busca atencion)\b", "medico"),
    (r"\b(tu familia|a los tuyos|los tuyos|en tu casa te esperan|acompanalo|alguien de confianza|disculpa\w*)\b", "abraza"),
    (r"\b(comida quedo|comemos|comes|muerdes|masticas|sabia bien|come con|comer con|dejes la comida)\b", "come"),
    (r"\b(correos|la factura el mismo dia|te escribe el jefe|la clave|dos pasos|direccion completa|una letra cambiada)\b", "computador"),
    (r"\b(aprender a nadar|ensenales a nadar|se esta ahogando|sal del agua|sacalo del agua)\b", "nada"),
    (r"\b(ventas|ganancia|intereses|se duplica|crece mas|flujo|por ciento)\b", "presenta"),
]]


def accion_de(frase):
    n = _norm(frase)
    return next((p for r, p in REGLAS if r.search(n)), None)


# ------------------------------------------------------------------ dónde duele
PARTES = [(re.compile(r), p) for r, p in [
    (r"\b(pecho|corazon|infarto)\b", "duele_pecho"), (r"\b(barriga|estomago|abdomen|colico|vomito|nauseas|comida)\b", "duele_barriga"), (r"\b(brazo|hombro|codo)\b", "duele_brazo"),
    (r"\b(muneca|mano|manos|dedos?|piel|ardor|arde|quema\w*)\b", "duele_mano"), (r"\b(cabeza|casco|ojos|mandibula|oidos?|muela|migrana)\b", "duele_cabeza"),
    (r"\b(espalda|columna|cintura|discos|cadera|musculos|huesos)\b", "duele")]]


def donde_duele(frase, escena=""):
    """La pose de dolor según la parte del cuerpo de la que se habla: primero la frase, luego el resto de la escena."""
    for x in (frase, escena):
        n = _norm(x)
        h = [(m.start(), p) for r, p in PARTES for m in [r.search(n)] if m]
        if h:
            return min(h)[1]
    return "duele"
