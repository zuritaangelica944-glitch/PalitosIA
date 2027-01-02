"""Lugares ilustrados y sucesos animados: lo que rodea al personaje según el contexto."""
import math

import skia

from .dibujos import buscar, dibujo
from .muneco import Muneco, TINTA, _curva, _linea, _pinta, suave

L = 0xFF6F6B62      # línea del decorado, más suave que la de los personajes
sin = math.sin


def ico(c, nombre, x, y, lado, alfa=1.0, giro=0.0, k=1.0):
    h = buscar(nombre)
    if not h or k <= 0 or alfa <= 0:
        return
    if alfa < 1:
        c.saveLayerAlpha(None, int(255 * alfa))
    dibujo(h).pintar(c, x, y, lado, k, giro)
    if alfa < 1:
        c.restore()


def rect(c, x, y, w, h, color, radio=6, borde=3.5, linea=L):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), radio, radio)
    c.drawRRect(r, _pinta(1, color, True))
    if borde:
        c.drawRRect(r, _pinta(borde, linea))


def lin(c, pts, w=3.5, color=L):
    c.drawPath(_linea(pts), _pinta(w, color))


def nube(c, x, y, e=1.0, color=0xFFFFFFFF):
    p = skia.Path()
    p.moveTo(x - 60 * e, y + 30 * e)
    p.cubicTo(x - 95 * e, y, x - 45 * e, y - 28 * e, x - 25 * e, y - 5 * e)
    p.cubicTo(x - 10 * e, y - 48 * e, x + 48 * e, y - 38 * e, x + 40 * e, y)
    p.cubicTo(x + 90 * e, y - 6 * e, x + 82 * e, y + 30 * e, x + 55 * e, y + 30 * e)
    p.close()
    c.drawPath(p, _pinta(1, color, True))
    c.drawPath(p, _pinta(3.5, 0xFFB9CBD6))


def engranaje(c, x, y, r, ang, color=0xFFC9CDD6, linea=L):
    p, n = skia.Path(), 10
    for i in range(n * 4):
        a = math.radians(ang) + i * math.pi / (n * 2)
        q = r if i % 4 in (0, 1) else r * .80
        (p.moveTo if i == 0 else p.lineTo)(x + q * math.cos(a), y + q * sin(a))
    p.close()
    c.drawPath(p, _pinta(1, color, True))
    c.drawPath(p, _pinta(3.5, linea))
    c.drawCircle(x, y, r * .3, _pinta(1, 0xFFFFFFFF, True))
    c.drawCircle(x, y, r * .3, _pinta(3.5, linea))


# ------------------------------------------------------------------ lugares (parte fija)
def _pared(c, W, H, S, pared, piso):
    c.clear(pared)
    c.drawRect(skia.Rect.MakeLTRB(0, S, W, H), _pinta(1, piso, True))


def _ventana(c, x, y, w, h, cielo=0xFFCDEBFA):
    rect(c, x, y, w, h, cielo, 8, 6)
    lin(c, [(x + w / 2, y), (x + w / 2, y + h)], 4)
    lin(c, [(x, y + h / 2), (x + w, y + h / 2)], 4)


def _oficina(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFF1F5FB, 0xFFE3D5C3)
    _ventana(c, W - 250, S - 640, 200, 220)
    ico(c, "bar chart", 130, S - 560, 150, .6)
    ico(c, "alarm clock", W * .5, S - 640, 90, .5)
    rect(c, W - 300, S - 170, 320, 22, 0xFFC99B6B)
    for x in (W - 275, W - 25):
        lin(c, [(x, S - 148), (x, S)], 7)
    ico(c, "laptop", W - 180, S - 225, 130, .85)
    ico(c, "potted plant", 80, S - 95, 190, .85)


def _fabrica(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFEEF1F4, 0xFFD3D6DB)
    for i in range(3):
        rect(c, 40 + i * (W / 3), S - 660, W / 3 - 90, 120, 0xFFDCEBF3)
    for y, w in ((S - 720, 18), (S - 505, 12)):
        lin(c, [(0, y), (W, y)], w, 0xFFB4BBC6)
        lin(c, [(0, y - w / 2), (W, y - w / 2)], 3)
        lin(c, [(0, y + w / 2), (W, y + w / 2)], 3)
    rect(c, -20, S - 120, W + 40, 34, 0xFF7C828E)
    for i in range(int(W / 90) + 1):
        c.drawCircle(i * 90 + 30, S - 103, 12, _pinta(1, 0xFFC5CAD3, True))
    for x in (90, W - 90):
        lin(c, [(x, S - 86), (x, S)], 9)


def _bodega(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFF7F0E4, 0xFFD9CDB9)
    for lado in (0, 1):
        x = 20 if not lado else W - 300
        for f in range(4):
            y = S - 60 - f * 165
            rect(c, x, y, 280, 14, 0xFFE08A3C, 2)
            for j in range(3):
                if (f * 3 + j + lado) % 5:
                    a = 70 + (f * 17 + j * 23) % 40
                    rect(c, x + 12 + j * 90, y - a, 76, a, 0xFFD7AE7C, 3)
                    lin(c, [(x + 50 + j * 90, y - a), (x + 50 + j * 90, y - a + 24)], 6, 0xFFEFDDBF)
        for q in (x, x + 280):
            lin(c, [(q, S - 640), (q, S)], 8, 0xFF3E6FB5)


def _obra(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFE3F2FA, 0xFFDCC8A4)
    nube(c, W * .22, S - 760, 1.2)
    nube(c, W * .72, S - 690, .9)
    # grúa
    x = W - 170
    for d in (-22, 22):
        lin(c, [(x + d, S), (x + d, S - 720)], 6, 0xFFE0A030)
    for i in range(12):
        y = S - i * 60
        lin(c, [(x - 22, y), (x + 22, y - 60)], 4, 0xFFE0A030)
    lin(c, [(x - W * .42, S - 720), (x + 120, S - 720)], 9, 0xFFE0A030)
    lin(c, [(x, S - 780), (x - W * .40, S - 720)], 4, 0xFFE0A030)
    lin(c, [(x - W * .34, S - 720), (x - W * .34, S - 560)], 3)
    rect(c, x - W * .34 - 45, S - 560, 90, 40, 0xFFB9BDC6)
    # muro en construcción
    for f in range(5):
        for j in range(4 - (f > 2)):
            rect(c, -20 + j * 82 + (f % 2) * 30, S - 44 - f * 44, 80, 42, 0xFFDB7F5B, 3, 3)
    ico(c, "construction", W * .60, S - 60, 120, .9)


def _hospital(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFEAF7F5, 0xFFCFE4E1)
    lin(c, [(0, S - 380), (W, S - 380)], 10, 0xFFBFE3DC)
    rect(c, 60, S - 640, 150, 150, 0xFFFFFFFF, 16)
    for a, b in (((135, S - 612), (135, S - 518)), ((88, S - 565), (182, S - 565))):
        lin(c, [a, b], 26, 0xFFE5534B)
    rect(c, W - 330, S - 130, 340, 50, 0xFFFFFFFF, 12)
    rect(c, W - 90, S - 170, 80, 45, 0xFFD7ECFA, 14)
    for x in (W - 310, W - 20):
        lin(c, [(x, S - 80), (x, S)], 7)
    lin(c, [(W - 300, S - 420), (W - 300, S - 130)], 5)
    rect(c, W - 330, S - 440, 60, 90, 0xFFD2F0FB, 12)
    rect(c, W - 230, S - 640, 190, 130, 0xFF20303A, 12)


def _escuela(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFFF6E2, 0xFFE2C9A0)
    rect(c, W * .05, S - 720, W * .90, 330, 0xFF3F7A63, 10, 12, 0xFFA9743F)
    ico(c, "books", 100, S - 70, 140, .9)
    ico(c, "globe showing americas", W - 100, S - 75, 140, .9)


def _casa(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFDF1EA, 0xFFE6CBAE)
    _ventana(c, W - 270, S - 640, 210, 230)
    rect(c, 70, S - 610, 150, 120, 0xFFFFFFFF, 6, 7, 0xFFB08050)
    ico(c, "mountain", 145, S - 550, 95, .8)
    ico(c, "couch and lamp", W - 160, S - 120, 270, .8)
    ico(c, "potted plant", 80, S - 90, 180, .85)


def _cocina(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFFF7E8, 0xFFE4DACB)
    for i in range(int(W / 90) + 1):
        for j in range(2):
            rect(c, i * 90, S - 390 + j * 90, 88, 88, 0xFFEAF3F2, 2, 2, 0xFFC9D6D4)
    rect(c, -20, S - 210, W + 40, 26, 0xFFB98A5E)
    for i in range(int(W / 210) + 1):
        rect(c, i * 210, S - 184, 206, 184, 0xFFF3E2CB, 4)
        lin(c, [(i * 210 + 170, S - 110), (i * 210 + 170, S - 80)], 6)
    ico(c, "pot of food", W - 150, S - 275, 150, .95)
    ico(c, "kitchen knife", 120, S - 270, 110, .9)


def _laboratorio(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFEFF0FB, 0xFFD4D6E6)
    for y in (S - 470, S - 640):
        rect(c, 40, y, W - 80, 14, 0xFFB9BEDB, 2)
        for i, n in enumerate(("test tube", "alembic", "books", "petri dish", "jar", "test tube")):
            ico(c, n, 100 + i * (W - 200) / 5, y - 55, 100, .55)
    rect(c, W - 330, S - 180, 350, 24, 0xFF8C93B8)
    lin(c, [(W - 300, S - 156), (W - 300, S)], 8)
    ico(c, "microscope", W - 170, S - 255, 160, .9)


def _calle(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFE1F1FB, 0xFFA9ABB0)
    colores = (0xFFF7D9C4, 0xFFDCE9D5, 0xFFF9E8B8, 0xFFD9DDF0, 0xFFF3CFD2)
    x, i = -20, 0
    while x < W:
        an, al = 150 + (i * 53) % 90, 300 + (i * 97) % 300
        rect(c, x, S - al, an, al + 4, colores[i % 5], 3)
        for vy in range(int(S - al + 34), int(S - 70), 72):
            for vx in (x + an * .2, x + an * .58):
                rect(c, vx, vy, 28, 36, 0xFFFFFFFF, 3, 2.5)
        x += an + 6
        i += 1
    c.drawRect(skia.Rect.MakeLTRB(0, S, W, S + 26), _pinta(1, 0xFFD5D3CC, True))
    for k in range(9):
        rect(c, k * W / 7, S + 90, W / 13, 14, 0xFFFFFFFF, 2, 0)


def _campo(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFDDF1FC, 0xFFB9DE9E)
    c.drawCircle(W - 150, S - 720, 70, _pinta(1, 0xFFFFE27A, True))
    for cx, r, col in ((W * .1, 420, 0xFFCBE8B4), (W * .85, 460, 0xFFC2E3AB), (W * .48, 520, 0xFFB4DB9B)):
        c.drawOval(skia.Rect.MakeLTRB(cx - r, S - r * .55, cx + r, S + r * .55), _pinta(1, col, True))
        c.drawPath(_curva((cx - r, S), (cx, S - r * 1.1), (cx + r, S)), _pinta(3, 0xFF9CC884))
    c.drawRect(skia.Rect.MakeLTRB(0, S, W, H), _pinta(1, 0xFFA9D58C, True))
    for i, n in enumerate(("deciduous tree", "evergreen tree", "sunflower", "deciduous tree")):
        ico(c, n, (90, W - 100, W * .24, W - 270)[i], S - (120, 130, 50, 80)[i], (260, 280, 110, 170)[i], .9)


def _noche(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFD5DDF4, 0xFFB4BEDD)
    c.drawCircle(W - 150, S - 700, 75, _pinta(1, 0xFFFFF3BF, True))
    c.drawCircle(W - 120, S - 720, 66, _pinta(1, 0xFFD5DDF4, True))
    for i in range(24):
        c.drawCircle((i * 311 + 70) % W, 60 + (i * 173) % int(S * .7), 3 + i % 3, _pinta(1, 0xFFFFFFFF, True))


def _altura(c, W, H, S, y0):
    """Trabajo en alturas: la plataforma está arriba y la ciudad, abajo."""
    _pared(c, W, H, S, 0xFFD9EFFB, 0xFFBFE0F2)
    nube(c, W * .2, S - 820, 1.3)
    nube(c, W * .78, S - 560, 1.1)
    x, i = -10, 0
    while x < W:
        an, al = 70 + (i * 37) % 50, 70 + (i * 61) % 120
        rect(c, x, H - al - (H - S) * .0, an, al, 0xFFC3D3E4, 2, 2.5, 0xFF9FB3C8)
        x += an + 4
        i += 1


def _bano(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFE9F6F8, 0xFFC9DDE2)
    for i in range(int(W / 100) + 1):
        for j in range(5):
            rect(c, i * 100, S - 510 + j * 102, 98, 100, 0xFFF7FCFD, 2, 2, 0xFFCFE2E6)
    rect(c, 70, S - 690, 190, 240, 0xFFD6EEF8, 24, 7, 0xFF8FB2BF)
    lin(c, [(110, S - 510), (190, S - 640)], 8, 0xFFFFFFFF)
    rect(c, 60, S - 330, 210, 46, 0xFFFFFFFF, 16)
    rect(c, 135, S - 284, 60, 284, 0xFFF2F6F7, 6)
    lin(c, [(165, S - 330), (165, S - 385), (200, S - 385), (200, S - 362)], 9, 0xFF9FB1B8)
    rect(c, W - 360, S - 190, 380, 165, 0xFFFFFFFF, 50, 5)
    lin(c, [(W - 60, S - 190), (W - 60, S - 620), (W - 170, S - 620)], 9, 0xFF9FB1B8)
    rect(c, W - 210, S - 620, 80, 20, 0xFF9FB1B8, 8, 0)


def _piscina(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFD3F0FC, 0xFFEBD9B4)
    ico(c, "palm tree", 110, S - 300, 420, .95)
    c.drawRect(skia.Rect.MakeLTRB(0, S - 150, W, S - 30), _pinta(1, 0xFF6CC7EA, True))
    lin(c, [(0, S - 30), (W, S - 30)], 12, 0xFFFFFFFF)
    ico(c, "beach with umbrella", W - 150, S - 260, 300, .95)
    ico(c, "ring buoy", W * .32, S - 190, 110, .95)


def _nada(c, W, H, S, y0):
    c.clear(0xFFFDFCF7)
    c.drawRect(skia.Rect.MakeLTRB(0, S, W, H), _pinta(1, 0xFFF3EFE2, True))


# ------------------------------------------------------------------ lugares según el tema
def _estante(c, x, y, w, items, lado=118, alfa=.95):
    rect(c, x, y, w, 20, 0xFFC99B6B, 4, 4)
    n = max(1, int(w // (lado * 1.12)))
    for i in range(n):
        ico(c, items[i % len(items)], x + w * (i + .5) / n, y - lado * .44, lado, alfa)


def _cultivo(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFDDF1FC, 0xFFA9774C)
    c.drawCircle(150, S - 760, 74, _pinta(1, 0xFFFFE27A, True))
    nube(c, W * .7, S - 800, 1.1)
    c.drawOval(skia.Rect.MakeLTRB(-300, S - 330, W * .75, S + 200), _pinta(1, 0xFFC2E3AB, True))
    c.drawOval(skia.Rect.MakeLTRB(W * .35, S - 270, W + 350, S + 200), _pinta(1, 0xFFB4DB9B, True))
    ico(c, "house with garden", W - 170, S - 300, 240, .95)
    c.drawRect(skia.Rect.MakeLTRB(0, S - 70, W, H), _pinta(1, 0xFFB98355, True))
    for j in range(5):
        y = S + 30 + j * 95
        lin(c, [(0, y), (W, y)], 7, 0xFF8F6139)
    for i in range(int(W / 150) + 1):
        ico(c, "seedling", 60 + i * 150, S - 100, 120, .95)
    for i in range(int(W / 190) + 1):
        ico(c, "herb", 90 + i * 190, S + 310, 120, .9)


def _tienda(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFFF6E6, 0xFFE3D9CC)
    for i in range(int(W / 90) + 1):
        c.drawRect(skia.Rect.MakeXYWH(i * 90, S - 880, 90, 70), _pinta(1, (0xFFE8584B, 0xFFFFFFFF)[i % 2], True))
        c.drawCircle(i * 90 + 45, S - 810, 45, _pinta(1, (0xFFE8584B, 0xFFFFFFFF)[i % 2], True))
    a = ("red apple", "glass of milk", "bread", "cheese wedge", "canned food", "plastic bottle", "carrot", "honey pot", "banana", "egg")
    for j, y in enumerate((S - 560, S - 380, S - 200)):
        _estante(c, 24, y, W * .36, a[j * 3:] + a[:j * 3])
        _estante(c, W * .64, y, W * .36 - 24, a[j * 3 + 2:] + a[:j * 3 + 2])
    for x in (30, W * .36 + 12, W * .65, W - 36):
        lin(c, [(x, S - 680), (x, S)], 9, 0xFF9A7048)


def _restaurante(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFBE9DD, 0xFFC99B78)
    rect(c, 50, S - 720, 250, 300, 0xFF3F5148, 8, 9, 0xFF9A7048)
    for i in range(5):
        lin(c, [(85, S - 660 + i * 48), (200 + (i * 37) % 60, S - 660 + i * 48)], 5, 0xFFE9F2EC)
    for x in (W * .5, W * .82):
        lin(c, [(x, 0), (x, S - 820)], 5)
        p = _linea([(x - 62, S - 760), (x - 26, S - 826), (x + 26, S - 826), (x + 62, S - 760)])
        p.close()
        c.drawPath(p, _pinta(1, 0xFFE0A33C, True))
        c.drawPath(p, _pinta(5))
    for x, n in ((150, "spaghetti"), (W - 150, "pot of food")):
        rect(c, x - 135, S - 190, 270, 22, 0xFFFFFFFF, 6)
        rect(c, x - 118, S - 168, 236, 60, 0xFFE8584B, 2)
        lin(c, [(x, S - 108), (x, S)], 11)
        ico(c, n, x, S - 250, 130)


def _parque(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFDDF1FC, 0xFF9CD07F)
    nube(c, W * .25, S - 800, 1.2)
    nube(c, W * .8, S - 690, .9)
    c.drawOval(skia.Rect.MakeLTRB(-200, S - 190, W + 200, S + 260), _pinta(1, 0xFFB4DB9B, True))
    c.drawRect(skia.Rect.MakeLTRB(0, S, W, H), _pinta(1, 0xFF9CD07F, True))
    ico(c, "deciduous tree", 120, S - 220, 430)
    ico(c, "playground slide", W - 190, S - 140, 330)
    ico(c, "evergreen tree", W * .68, S - 190, 230, .9)
    for i in range(7):
        ico(c, ("tulip", "sunflower")[i % 2], 70 + i * W / 7, S + 300 + 50 * (i % 2), 100)


def _bosque(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFE3F3EA, 0xFF93BF7C)
    for i in range(9):
        ico(c, "evergreen tree", -20 + i * W / 7.5, S - 260 - 50 * (i % 2), 420, .45)
    for i, x in enumerate((90, W - 90, W * .30, W * .74)):
        ico(c, ("deciduous tree", "evergreen tree")[i % 2], x, S - (210, 200, 130, 120)[i], (460, 440, 280, 260)[i])
    for i, n in enumerate(("mushroom", "herb", "fallen leaf", "rock", "mushroom")):
        ico(c, n, 110 + i * W / 5, S + 300 + 40 * (i % 2), 105)


def _playa(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFD6F0FC, 0xFFF1DDAE)
    c.drawCircle(W - 160, S - 760, 78, _pinta(1, 0xFFFFE27A, True))
    c.drawRect(skia.Rect.MakeLTRB(0, S - 330, W, S - 90), _pinta(1, 0xFF6CC7EA, True))
    ico(c, "sailboat", W * .36, S - 375, 150)
    c.drawOval(skia.Rect.MakeLTRB(-200, S - 150, W + 200, S + 120), _pinta(1, 0xFFF1DDAE, True))
    ico(c, "palm tree", 100, S - 260, 480)
    ico(c, "beach with umbrella", W - 160, S - 90, 300)
    for i, n in enumerate(("spiral shell", "crab", "coconut")):
        ico(c, n, W * (.2 + .3 * i), S + 310, 100)


def _mar(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFBFE7F6, 0xFFEBDDB4)
    for i in range(6):
        c.drawRect(skia.Rect.MakeLTRB(0, i * S / 6, W, S), _pinta(1, 0x1A2E93C4, True))
    for i in range(5):
        p = _linea([(W * (.05 + .22 * i), 0), (W * (.12 + .22 * i), 0), (W * (.02 + .22 * i), S), (W * (-.12 + .22 * i), S)])
        c.drawPath(p, _pinta(1, 0x22FFFFFF, True))
    for x, l in ((90, 230), (W - 100, 260), (W * .30, 150)):
        ico(c, "coral", x, S - l * .36, l)
    for i, n in enumerate(("spiral shell", "crab", "rock", "oyster")):
        ico(c, n, 130 + i * W / 4, S + 310, 105)


def _cielo(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFCBE8FA, 0xFFA3A9B3)
    for x, y, e in ((.18, 800, 1.3), (.78, 690, 1.1), (.4, 560, .8), (.9, 420, .9), (.1, 380, 1)):
        nube(c, W * x, S - y, e)
    c.drawRect(skia.Rect.MakeLTRB(0, S - 46, W, S), _pinta(1, 0xFFA9D58C, True))
    for k in range(9):
        rect(c, k * W / 6, S + 300, W / 11, 18, 0xFFFFFFFF, 2, 0)
    rect(c, W - 150, S - 300, 50, 256, 0xFFE5E8EC, 2)
    rect(c, W - 185, S - 372, 120, 76, 0xFF8FD3F7, 8)


def _espacio(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFC9C8EC, 0xFFD9D7E2)
    for i in range(46):
        c.drawCircle((i * 311 + 70) % W, 40 + (i * 173) % int(S - 90), 3 + i % 4, _pinta(1, 0xFFFFFFFF, True))
    ico(c, "ringed planet", W - 170, S - 760, 250)
    ico(c, "globe showing americas", 150, S - 560, 190)
    ico(c, "satellite", W - 130, S - 420, 150)
    for x, y, a in ((150, 60, 70), (W * .5, 330, 110), (W - 170, 90, 85), (W * .22, 400, 60)):
        c.drawOval(skia.Rect.MakeXYWH(x - a, S + y - a * .3, a * 2, a * .6), _pinta(1, 0xFFBDBACB, True))
        c.drawOval(skia.Rect.MakeXYWH(x - a, S + y - a * .3, a * 2, a * .6), _pinta(3.5, 0xFF8F8CA3))


def _dormitorio(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFDCE0F5, 0xFFC7B299)
    rect(c, W - 300, S - 740, 230, 260, 0xFF7F8CC4, 8, 9, 0xFFFFFFFF)
    c.drawCircle(W - 180, S - 620, 46, _pinta(1, 0xFFFFF3BF, True))
    c.drawCircle(W - 160, S - 632, 40, _pinta(1, 0xFF7F8CC4, True))
    for x, y in ((40, 200), (90, 120), (200, 60), (60, 60)):
        c.drawCircle(W - 300 + x, S - 740 + y, 4, _pinta(1, 0xFFFFFFFF, True))
    ico(c, "bed", 190, S - 130, 400)
    rect(c, W - 190, S - 170, 130, 170, 0xFFB98A5E, 6)
    lin(c, [(W - 190, S - 88), (W - 60, S - 88)], 4)
    ico(c, "alarm clock", W - 125, S - 225, 105)
    rect(c, 90, S - 640, 180, 130, 0xFFFFFFFF, 6, 7, 0xFFB08050)
    ico(c, "crescent moon", 180, S - 575, 90)


def _lavanderia(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFE8F4F6, 0xFFD3D9DF)
    c.drawPath(_curva((-10, S - 800), (W / 2, S - 720), (W + 10, S - 800)), _pinta(5))
    for i, n in enumerate(("t shirt", "jeans", "socks", "dress", "t shirt")):
        x = W * (.1 + .2 * i)
        ico(c, n, x, S - 690 + 30 * sin(math.pi * (.1 + .2 * i)), 165)
    for x in (30, W - 290):
        rect(c, x, S - 330, 260, 330, 0xFFFFFFFF, 16, 6)
        rect(c, x + 16, S - 314, 228, 50, 0xFFDDE6EA, 8, 3.5)
        c.drawCircle(x + 210, S - 289, 13, _pinta(1, 0xFF3D9BE0, True))
        c.drawCircle(x + 130, S - 135, 92, _pinta(1, 0xFF9CD3EE, True))
        c.drawCircle(x + 130, S - 135, 92, _pinta(10, 0xFF8A97A3))
    ico(c, "lotion bottle", 110, S - 385, 110)


def _gimnasio(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFEAEFF7, 0xFFAEB6C6)
    rect(c, 50, S - 780, W - 100, 330, 0xFFD5E8F5, 6, 7)
    for i in range(4):
        lin(c, [(140 + i * W / 4, S - 500), (230 + i * W / 4, S - 720)], 9, 0xFFEFF8FD)
    for y in (S - 230, S - 110):
        rect(c, 20, y, 300, 14, 0xFF6B7484, 3)
        for i in range(3):
            x = 70 + i * 98
            lin(c, [(x - 20, y - 24), (x + 20, y - 24)], 9, 0xFF6B7484)
            for d in (-26, 26):
                rect(c, x + d - 9, y - 48, 18, 46, (0xFFE8584B, 0xFF3D9BE0, 0xFFFFC928)[i], 5)
    ico(c, "boxing glove", W - 120, S - 330, 150)
    c.drawCircle(W - 150, S - 90, 88, _pinta(1, 0xFF8FD3F7, True))
    c.drawCircle(W - 150, S - 90, 88, _pinta(6))


def _cuerpo(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFBDCDD, 0xFFE79AA0)
    for k, col in ((.0, 0xFFF6C3C6), (.5, 0xFFF3B3B8)):
        for lado in (0, 1):
            p = skia.Path()
            p.moveTo(W if lado else 0, 0)
            for i in range(13):
                x = (120 - 60 * k) + 34 * sin(i * 1.3 + k * 4 + lado * 2)
                p.lineTo(W - x if lado else x, S * i / 12)
            p.lineTo(W if lado else 0, S)
            p.close()
            c.drawPath(p, _pinta(1, col, True))
    for i in range(6):
        c.drawOval(skia.Rect.MakeXYWH(40 + i * W / 6, S + 250 + 60 * (i % 2), 120, 54), _pinta(1, 0xFFF0B1B5, True))


def _boca(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFF9CDD0, 0xFFE8848C)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 40), _pinta(1, 0xFFEFA0A6, True))
    n = 7 if W < H else 12
    for i in range(n):
        x = W * i / n
        rect(c, x + 5, -60, W / n - 10, 165 + 26 * sin(math.pi * (i + .5) / n), 0xFFFFFFFF, 34, 5, 0xFF8A6A6C)
        rect(c, x + 5, S - 120 - 22 * sin(math.pi * (i + .5) / n), W / n - 10, 190, 0xFFFFFFFF, 34, 5, 0xFF8A6A6C)
    c.drawOval(skia.Rect.MakeLTRB(-W * .1, S - 34, W * 1.1, H + 300), _pinta(1, 0xFFE8848C, True))
    c.drawPath(_curva((-10, S + 50), (W / 2, S - 112), (W + 10, S + 50)), _pinta(5, 0xFF9C4B53))
    for i in range(26):
        c.drawCircle((i * 197 + 50) % W, S + 90 + (i * 83) % int(max(60, H - S - 110)), 9 + i % 5, _pinta(1, 0xFFDB6C76, True))


def _nevado(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFDCEBF7, 0xFFF4F9FD)
    for x, a, b in ((W * .2, 420, 560), (W * .8, 460, 640), (W * .5, 380, 420)):
        p = _linea([(x - a, S), (x, S - b), (x + a, S)])
        p.close()
        c.drawPath(p, _pinta(1, 0xFFB5CBE0, True))
        c.drawPath(p, _pinta(4, 0xFF8AA4BE))
        q = _linea([(x - a * .3, S - b * .7), (x, S - b), (x + a * .3, S - b * .7), (x + a * .12, S - b * .62), (x, S - b * .72), (x - a * .14, S - b * .6)])
        q.close()
        c.drawPath(q, _pinta(1, 0xFFFFFFFF, True))
    c.drawRect(skia.Rect.MakeLTRB(0, S - 4, W, H), _pinta(1, 0xFFF4F9FD, True))
    ico(c, "evergreen tree", 90, S - 130, 280)
    ico(c, "snowman", W - 130, S - 105, 230)
    for i in range(4):
        ico(c, "ice", 130 + i * W / 4, S + 320, 90, .7)


def _antiguo(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFFBEFD2, 0xFFE2C792)
    c.drawCircle(W * .5, S - 720, 84, _pinta(1, 0xFFFFD98A, True))
    ico(c, "great pyramid of giza", W * .5, S - 130, 420, .6)
    for x in (70, 210, W - 210, W - 70):
        rect(c, x - 46, S - 560, 92, 32, 0xFFF7F1E3, 4)
        rect(c, x - 34, S - 528, 68, 500, 0xFFF7F1E3, 2)
        for d in (-14, 4):
            lin(c, [(x + d, S - 515), (x + d, S - 40)], 3, 0xFFCDBF9F)
        rect(c, x - 46, S - 30, 92, 30, 0xFFF7F1E3, 4)
    for a, b in ((10, 272), (W - 272, W - 10)):
        rect(c, a, S - 620, b - a, 58, 0xFFEFE5CD, 3)
    ico(c, "amphora", W * .36, S - 62, 140)


def _taller(c, W, H, S, y0):
    _pared(c, W, H, S, 0xFFF1E9DD, 0xFFCBB79C)
    rect(c, 50, S - 760, W - 100, 400, 0xFFE2C79C, 8, 7, 0xFF9A7048)
    for i, n in enumerate(("hammer", "wrench", "carpentry saw", "screwdriver", "axe", "scissors", "straight ruler", "paintbrush")):
        k = 4 if W < H else 8
        ico(c, n, 50 + (W - 100) * (i % k + .5) / k, S - 660 + 190 * (i // k), 150)
    for x in (-20, W - 290):
        rect(c, x, S - 210, 310, 30, 0xFFB98A5E)
        lin(c, [(x + 50, S - 180), (x + 50, S)], 13, 0xFF9A7048)
        lin(c, [(x + 260, S - 180), (x + 260, S)], 13, 0xFF9A7048)
    ico(c, "toolbox", 120, S - 262, 130)
    ico(c, "gear", W - 130, S - 262, 120)


_TEMA = (0xFFFFF4D6, 0xFFE4F2FB, 0xFFFCE7E1, 0xFFE6F4E1, 0xFFEFE7FA)
_PISO = (0xFFEBD8A6, 0xFFBFD9EA, 0xFFEBC3B7, 0xFFBFDDB4, 0xFFD3C3EC)


def tema_de_fondo(c, nombres, W, H, S, num, toma, t):
    """Un lugar hecho con los dibujos del propio tema: estantes, cuadros, tablero o móviles colgando."""
    nombres = list(nombres) or ["star", "light bulb"]
    i = num % 5
    k = ("tema", tuple(nombres), W, H, S, num, toma)
    estilo = (num + toma) % 4
    it = [nombres[(j + num) % len(nombres)] for j in range(max(6, len(nombres)))]
    if k not in _fotos:
        sup = skia.Surface(int(W), int(H))
        q = sup.getCanvas()
        _pared(q, W, H, S, _TEMA[i], _PISO[i])
        ancho = W * .30
        if estilo == 0:  # estantes con cosas del tema
            for j, y in enumerate((S - 560, S - 370, S - 180)):
                _estante(q, 20, y, ancho, it[j:] + it[:j], 128)
                _estante(q, W - 20 - ancho, y, ancho, it[j + 1:] + it[:j + 1], 128)
        elif estilo == 1:  # cuadros
            for j, (x, y, l) in enumerate(((.15, 520, 230), (.85, 560, 250), (.14, 230, 200), (.86, 240, 210))):
                rect(q, W * x - l / 2, S - y - l / 2, l, l, 0xFFFFFFFF, 6, 10, 0xFFB08050)
                ico(q, it[j], W * x, S - y, l * .74)
        elif estilo == 2:  # los grandes del tema, como edificios del paisaje
            for cx, r in ((.05, 420), (.95, 460), (.5, 520)):
                q.drawOval(skia.Rect.MakeLTRB(W * cx - r, S - r * .42, W * cx + r, S + r * .42), _pinta(1, _PISO[i], True))
            q.drawRect(skia.Rect.MakeLTRB(0, S, W, H), _pinta(1, _PISO[i], True))
            ico(q, it[0], 130, S - 190, 400)
            ico(q, it[1], W - 130, S - 200, 420)
        q.drawRect(skia.Rect.MakeLTRB(0, 0, W, S), _pinta(1, 0x73000000 | (_TEMA[i] & 0xFFFFFF), True))  # suave: no compite con lo que se dibuja
        for j in range(6):  # el piso también cuenta el tema
            ico(q, it[j % len(it)], W * (.1 + .16 * j), S + (H - S) * (.70 if j % 2 else .86), 110, .34, (-14, 10, -6, 16, -10, 8)[j])
        _fotos[k] = sup.makeImageSnapshot()
        if len(_fotos) > 40:
            _fotos.pop(next(iter(_fotos)))
    c.drawImage(_fotos[k], 0, 0) if k in _fotos else None
    if estilo == 3:  # móviles que se mecen
        for j, (x, y) in enumerate(((.10, 620), (.27, 800), (.90, 640), (.74, 820), (.12, 300), (.88, 290))):
            a = 5 * sin(t * 1.3 + j * 1.7)
            c.save()
            c.translate(W * x, 0)
            c.rotate(a * .5)
            lin(c, [(0, 0), (0, S - y - 70)], 3.5, 0xFF8A857A)
            ico(c, it[j % len(it)], 0, S - y, 165, 1, a)
            c.restore()


LUGARES = dict(nada=_nada, oficina=_oficina, fabrica=_fabrica, bodega=_bodega, obra=_obra, altura=_altura, hospital=_hospital, escuela=_escuela,
               bano=_bano, piscina=_piscina, casa=_casa, cocina=_cocina, laboratorio=_laboratorio, calle=_calle, campo=_campo, noche=_noche,
               cultivo=_cultivo, tienda=_tienda, restaurante=_restaurante, parque=_parque, bosque=_bosque, playa=_playa, mar=_mar, cielo=_cielo, espacio=_espacio,
               dormitorio=_dormitorio, lavanderia=_lavanderia, gimnasio=_gimnasio, cuerpo=_cuerpo, boca=_boca, nevado=_nevado, antiguo=_antiguo, taller=_taller, tema=_nada)
_fotos = {}


def pintar_lugar(c, nombre, W, H, S, y0, t):
    """Fondo fijo (se dibuja una vez y se reutiliza) más sus partes que se mueven."""
    nombre = nombre if nombre in LUGARES else "nada"
    k = (nombre, W, H, S)
    if k not in _fotos:
        sup = skia.Surface(int(W), int(H))
        LUGARES[nombre](sup.getCanvas(), W, H, S, y0)
        _fotos[k] = sup.makeImageSnapshot()
    c.drawImage(_fotos[k], 0, 0)
    if nombre == "fabrica":
        engranaje(c, 120, S - 330, 88, t * 40, 0xFFD5D9E1)
        engranaje(c, 262, S - 262, 62, -t * 57 + 12, 0xFFE3D3B4)
        for i in range(int(W / 330) + 2):
            x = (i * 330 + t * 60) % (W + 330) - 120
            rect(c, x, S - 196, 90, 74, 0xFFD7AE7C, 4)
    elif nombre == "hospital":
        p = skia.Path()
        for i in range(60):
            q = (i / 60 * 2 + t * .9) % 1
            y = {True: -34, False: 0}[.42 < q < .47] + {True: 22, False: 0}[.48 < q < .52]
            (p.moveTo if i == 0 else p.lineTo)(W - 222 + i * 2.9, S - 572 + y)
        c.drawPath(p, _pinta(4, 0xFF6BE58C))
    elif nombre == "calle":
        ico(c, "automobile", W + 150 - (t * 190) % (W + 500), S + 62, 170, 1)
    elif nombre == "lavanderia":
        for x in (30, W - 290):
            c.save()
            c.translate(x + 130, S - 135)
            c.rotate(t * 210)
            ico(c, "t shirt", 22, 10, 92)
            ico(c, "socks", -34, -20, 62)
            c.restore()
    elif nombre == "cielo":
        ico(c, "airplane", -150 + (t * 120) % (W + 400), S - 640 + 20 * sin(t), 190, 1, 45)
    elif nombre == "espacio":
        for i in range(12):
            c.drawCircle((i * 311 + 70) % W, 40 + (i * 173) % int(S - 90), 3 + 4 * abs(sin(t * 1.6 + i)), _pinta(1, 0xFFFFFFFF, True))
    elif nombre == "mar":
        for i in range(4):
            x = (i * W * .33 + t * (40 + 12 * i)) % (W + 240) - 120
            c.save()
            c.translate(x, S - 250 - i * 165 + 14 * sin(t * 2 + i))
            c.scale(-1, 1)
            ico(c, ("fish", "tropical fish", "blowfish", "fish")[i], 0, 0, 120)
            c.restore()
        for i in range(9):
            q = (t * .22 + i / 9) % 1
            c.drawCircle(W * ((i * .37) % 1) + 12 * sin(t * 2 + i), S - q * S * .8, 7 + i % 4 * 3, _pinta(3.5, 0xCCFFFFFF))
    elif nombre == "cuerpo":
        for i in range(12):
            q = (t * .09 + i / 12) % 1
            x, y = W * ((i * .41 + .08) % 1) + 30 * sin(t + i), S - q * (S + 80) + 40
            c.save()
            c.translate(x, y)
            c.rotate(30 * sin(t * .8 + i))
            c.drawOval(skia.Rect.MakeXYWH(-34, -24, 68, 48), _pinta(1, 0xFFE8767D, True))
            c.drawOval(skia.Rect.MakeXYWH(-17, -11, 34, 22), _pinta(1, 0xFFD65A63, True))
            c.restore()
    elif nombre == "nevado":
        for i in range(26):
            c.drawCircle((i * 197 + 30 * sin(t + i)) % W, (i * 131 + t * (70 + i % 5 * 14)) % S, 5 + i % 4, _pinta(1, 0xFFFFFFFF, True))
    elif nombre == "restaurante":
        for x in (150, W - 150):
            for i in range(2):
                q = (t * .45 + i / 2) % 1
                c.drawPath(_curva((x - 14 + i * 24, S - 320 - q * 60), (x + 4 + i * 24, S - 338 - q * 60), (x - 14 + i * 24, S - 358 - q * 60)), _pinta(5, 0x55777777))
    elif nombre in ("campo", "obra", "altura", "parque", "cultivo", "playa", "bosque"):
        for i in range(3):
            x = (i * W * .4 + t * 26) % (W + 160) - 80
            y = S - 640 - i * 70 + 10 * sin(t * 3 + i)
            a = 14 * sin(t * 7 + i * 2)
            c.drawPath(_linea([(x - 26, y - a), (x, y), (x + 26, y - a)]), _pinta(4, 0xFF66727C))
    elif nombre == "piscina":
        for j in range(3):
            p = skia.Path()
            for i in range(int(W / 30) + 2):
                (p.moveTo if i == 0 else p.lineTo)(i * 30, S - 125 + j * 34 + 6 * sin(i * .55 + t * 2.2 + j * 1.4))
            c.drawPath(p, _pinta(5, 0xCCFFFFFF))
    elif nombre == "bano":
        q = (t * .8) % 1
        c.drawOval(skia.Rect.MakeXYWH(196, S - 360 + 30 * q * q, 8, 13), _pinta(1, 0xFF5BB8F5, True))
    elif nombre == "noche":
        for i in range(8):
            c.drawCircle((i * 311 + 70) % W, 60 + (i * 173) % int(S * .7), 3 + 3 * abs(sin(t * 1.5 + i)), _pinta(1, 0xFFFFFFFF, True))
    elif nombre == "cocina":
        for i in range(3):
            q = (t * .4 + i / 3) % 1
            c.drawPath(_curva((W - 170 + i * 22, S - 330 - q * 90), (W - 150 + i * 22, S - 350 - q * 90), (W - 170 + i * 22, S - 372 - q * 90)), _pinta(5, 0x55777777))


# ------------------------------------------------------------------ sucesos
def _estallido(c, x, y, r, k, texto_fn, palabra, color=0xFFFFD24D):
    if k <= 0:
        return
    z = min(1, k * 4) * (1 + .15 * math.exp(-k * 5) * sin(k * 30))
    p = skia.Path()
    for i in range(24):
        a = i * math.pi / 12
        q = r * (1 if i % 2 else .72) * z
        (p.moveTo if i == 0 else p.lineTo)(x + q * 1.35 * math.cos(a), y + q * sin(a))
    p.close()
    c.drawPath(p, _pinta(1, color, True))
    c.drawPath(p, _pinta(5))
    if z > .7:
        texto_fn(c, palabra, x, y, r * 2, 1, int(r * .62) // 2 * 2, titulo=True, centrar_v=True)


def _plataforma(c, x0, x1, y, S):
    for x in (x0 + 26, x1 - 26):
        lin(c, [(x, y), (x, S + 30)], 11, 0xFF8893A3)
    n = 5
    for i in range(n):
        a, b = y + 20 + (S - y) * i / n, y + 20 + (S - y) * (i + 1) / n
        lin(c, [(x0 + 26, a), (x1 - 26, b)], 5, 0xFFA5AFBC)
        lin(c, [(x0 + 26, b), (x1 - 26, b)], 7, 0xFF8893A3)
    rect(c, x0, y, x1 - x0, 24, 0xFFE3B36B, 4, 4.5, TINTA)


def suceso_altura(c, e, t, T, texto_fn, protegido):
    """Caída desde una plataforma: con arnés, la cuerda frena; sin él, aparece la alerta."""
    W, S = e.W, e.suelo
    alto = 350 if e.v else 300
    y = S - (440 if e.v else 330)
    x0, x1 = (-10, W * .52) if e.v else (W * .28, W * .52)
    inicio = min(2.2, T * .3)
    acc = {"casco", "chaleco"} | ({"arnes"} if protegido else set())
    x = x0 + (x1 - x0) * .55
    ancla = (x1 + 75, y - alto - 60)
    _plataforma(c, x0, x1, y, S)
    if protegido:
        lin(c, [(x0 + 26, y), (x0 + 26, ancla[1])], 12, 0xFF8893A3)
        lin(c, [(x0 + 20, ancla[1]), (x1 + 130, ancla[1])], 14, 0xFF8893A3)
        c.drawCircle(*ancla, 13, _pinta(6, 0xFFE5533D))
    k = t - inicio
    if k < 0:
        paso = suave(t / inicio)
        px, py = x + (x1 - x) * paso * .8, y
        m = Muneco([(0, "camina", "feliz")], 0, 0, acc)
        m.pintar(c, px, py, alto, t, e.boca(t))
    else:
        largo = 185
        g = 1500
        cae = .5 * g * k * k
        px = x1 + 75
        if protegido:
            tope = math.sqrt(2 * largo / g)
            if k > tope:
                q = k - tope
                cae = largo + 46 * math.exp(-q * 1.7) * sin(q * 9)
                px += 34 * math.exp(-q * .8) * sin(q * 2.6)
        py = y + cae
        if protegido or cae < S - y + 500:
            pose = "celebra" if protegido and k > 2.2 else "cae"
            m = Muneco([(0, pose, "feliz" if pose == "celebra" else "sorpresa")], 0, 0, acc)
            if protegido:
                c.drawPath(_curva(ancla, ((ancla[0] + px) / 2 + 6, (ancla[1] + py - alto * .62) / 2), (px, py - alto * .60)), _pinta(7, 0xFFE5533D))
            else:
                for i in range(4):
                    lin(c, [(px - 60 + i * 40, py - alto - 40 - i % 2 * 30), (px - 60 + i * 40, py - alto - 150)], 5, 0xAA555555)
            m.pintar(c, px, py, alto, t, 0, sombra=False)
        if protegido:
            if .45 < k:
                _estallido(c, W * .80 if e.v else W * .70, y - alto * .2 if not e.v else S - 640, 92, k - .45, texto_fn, "¡Clac!")
        elif k > .75:
            q = k - .75
            z = 1 + .06 * sin(q * 9)
            ico(c, "warning", W * .74 if e.v else W * .66, y + 60 if e.v else y - 20, 300 * z, 1, 0, min(1, q * 2.2))
            for i, (n, dx) in enumerate((("fracture leg", -105), ("ambulance", 105))):
                ico(c, n, (W * .74 if e.v else W * .72) + dx, S - 130 if e.v else S - 110, 200, 1, 0, min(1, max(0, q - 1 - i * .7) * 2))


def suceso(c, e, nombre, t, T, x, cabeza, texto_fn, acc):
    """Efectos sobre el personaje. x = centro; cabeza = altura de la parte de arriba de la cabeza."""
    W, S = e.W, e.suelo
    i0 = .9
    k = t - i0
    if nombre == "objeto_cae":
        ciclo = (t - i0) % 3.2
        if t > i0:
            choque = .52
            if ciclo < choque:
                y = cabeza - 420 + 420 * (ciclo / choque) ** 2
                ico(c, "wrench", x + 6, y - 40, 105, 1, ciclo * 260)
            elif "casco" in acc:
                q = ciclo - choque
                ico(c, "wrench", x + 6 + q * 330, cabeza - 40 - 330 * q + 900 * q * q, 105, max(0, 1 - max(0, q - .8) * 4), q * 420)
                if q < 1.1:
                    _estallido(c, x - 190, cabeza - 30, 76, q, texto_fn, "¡Toc!")
            else:
                q = ciclo - choque
                if q < 1.6:
                    _estallido(c, x - 180, cabeza - 40, 84, q, texto_fn, "¡Ay!", 0xFFFF8E7A)
                for j in range(3):
                    a = t * 4 + j * 2.1
                    ico(c, "star", x + 105 * math.cos(a), cabeza - 24 + 24 * sin(a), 48)
    elif nombre == "derrame":
        c.drawOval(skia.Rect.MakeXYWH(x - 170, S - 12, 340, 40), _pinta(1, 0xFF9AD3F2, True))
        c.drawOval(skia.Rect.MakeXYWH(x - 170, S - 12, 340, 40), _pinta(4, 0xFF4B9CC8))
        ico(c, "warning", x - 290, S - 85, 150, 1, 6 * sin(t * 5), min(1, max(0, k) * 2))
    elif nombre == "fuego":
        for j in range(5):
            q = (t * .5 + j / 5) % 1
            c.drawCircle(W - 210 + 60 * sin(j * 2 + t), S - 170 - q * 520, 30 + 70 * q, _pinta(1, (int(120 * (1 - q)) << 24) | 0x6B6B6B, True))
        for j, (dx, l) in enumerate(((-300, 170), (-200, 260), (-90, 190))):
            ico(c, "fire", W + dx, S - l * .42, l * (1 + .07 * sin(t * 11 + j)), 1, 4 * sin(t * 9 + j), min(1, max(0, t - .2 * j) * 2))
    elif nombre == "electricidad":
        if int(t * 7) % 3:
            for j in range(4):
                a = j * 1.6 + int(t * 9)
                x0, y0 = x + 150 * math.cos(a), cabeza + 170 + 190 * sin(a)
                lin(c, [(x0, y0), (x0 + 34, y0 - 42), (x0 + 12, y0 - 50), (x0 + 52, y0 - 104)], 9, 0xFFFFC21A)
        ico(c, "high voltage", x + 270, cabeza + 60, 190 * (1 + .05 * sin(t * 14)), 1, 0, min(1, t * 1.6))
    elif nombre == "idea":
        x, cabeza = x + 215, cabeza + 120
        ico(c, "light bulb", x, cabeza - 105, 120 * (1 + .05 * sin(t * 5)), 1, 0, min(1, max(0, k) * 2))
        if k > .5:
            for j in range(8):
                a = j * math.pi / 4 + t * .5
                lin(c, [(x + 80 * math.cos(a), cabeza - 110 + 80 * sin(a)), (x + 104 * math.cos(a), cabeza - 110 + 104 * sin(a))], 7, 0xFFFFC21A)
    elif nombre == "dinero":
        for j in range(12):
            y = (j * 173 + t * (240 + j * 11)) % (S - 60)
            ico(c, "coin" if j % 3 else "dollar banknote", (j * 263 + 70) % W, y, 74, .95, t * 90 + j * 40)
    elif nombre == "estres":
        p = skia.Path()
        n = 130
        for j in range(int(n * min(1, t / 1.6)) + 2):
            a = j * .52 + t * .8
            r = 40 + 34 * sin(j * 1.7)
            (p.moveTo if j == 0 else p.lineTo)(x + r * 2.1 * math.cos(a), cabeza - 95 + r * sin(a))
        c.drawPath(p, _pinta(5))
        for j in range(5):
            a = t * 1.1 + j * 1.26
            ico(c, ("envelope", "alarm clock", "page facing up", "mobile phone", "red exclamation mark")[j], x + 250 * math.cos(a), cabeza + 40 + 120 * sin(a), 88, 1, 12 * sin(t * 4 + j))
    elif nombre == "corazon":
        b = 1 + .13 * max(0, sin(t * 7)) ** 3
        ico(c, "red heart", x + (250 if not e.v else 270), cabeza + 130, 230 * b, 1, 0, min(1, t * 1.5))
    elif nombre == "crecimiento":
        x0 = x + 150
        for j in range(4):
            q = suave((t - .5 - j * .3) / .5)
            h = (70 + 75 * j) * q
            if h > 2:
                rect(c, x0 + j * 72, S - h, 56, h, (0xFFFFD24D, 0xFFFFA48F, 0xFF8FD3F7, 0xFFA5DE9B)[j], 4, 5, TINTA)
        ico(c, "chart increasing", x - 250, cabeza + 90, 180, 1, 0, min(1, max(0, t - 1.4)))
    elif nombre == "engranajes":
        engranaje(c, x + 260, cabeza + 50, 105, t * 50, 0xFFFFD24D, TINTA)
        engranaje(c, x + 395, cabeza + 190, 78, -t * 67 + 9, 0xFF8FD3F7, TINTA)
        engranaje(c, x - 265, cabeza + 90, 88, t * 44, 0xFFFFA48F, TINTA)
    elif nombre == "alerta":
        a = .5 + .5 * sin(t * 6)
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, e.H), _pinta(34, (int(150 * a) << 24) | 0xE5402F))
        ico(c, "warning", x, cabeza - 120, 190 * (1 + .07 * a), 1, 0, min(1, t * 2))
    elif nombre == "mosquitos":
        for j in range(7):
            a = t * (.9 + .13 * j) + j * .9
            x1, y1 = x + (290 + 50 * sin(t * 1.9 + j)) * math.cos(a), cabeza + 130 + 210 * sin(a * 1.3) + 14 * sin(t * 23 + j)
            ico(c, "mosquito", x1, y1, 74 + 12 * (j % 3), 1, 14 * sin(t * 19 + j), min(1, max(0, t - j * .15) * 2))
        for j in range(3):  # agua quieta donde nacen
            q = (t * .5 + j / 3) % 1
            c.drawOval(skia.Rect.MakeXYWH(W - 190 - 70 * q, S + 2 - 9 * q, 140 * q, 18 * q), _pinta(3, (int(200 * (1 - q)) << 24) | 0x3C8DB8))
        ico(c, "bucket", W - 190, S - 62, 150)
    elif nombre == "sol":
        for j in range(12):
            a = j * math.pi / 6 + t * .35
            r = 190 + 16 * sin(t * 4 + j)
            lin(c, [(W - 190 + 130 * math.cos(a), S - 760 + 130 * sin(a)), (W - 190 + r * math.cos(a), S - 760 + r * sin(a))], 11, 0xFFFFB52E)
        c.drawCircle(W - 190, S - 760, 112 + 4 * sin(t * 3), _pinta(1, 0xFFFFD24D, True))
        c.drawCircle(W - 190, S - 760, 112 + 4 * sin(t * 3), _pinta(5))
        for j in range(4):
            q = (t * .7 + j / 4) % 1
            a, b = (W - 290, S - 660), (x + 60, cabeza + 120)
            lin(c, [(a[0] + (b[0] - a[0]) * q + j * 26, a[1] + (b[1] - a[1]) * q), (a[0] + (b[0] - a[0]) * min(1, q + .13) + j * 26, a[1] + (b[1] - a[1]) * min(1, q + .13))], 8, (int(230 * sin(q * 3.14)) << 24) | 0xF2803A)
    elif nombre == "tormenta":
        c.drawRect(skia.Rect.MakeLTRB(-60, -60, W + 60, S), _pinta(1, 0x66303B55, True))
        rel = (t % 2.6)
        if rel < .09 or .16 < rel < .22:
            c.drawRect(skia.Rect.MakeLTRB(-60, -60, W + 60, S), _pinta(1, 0xB0FFFFFF, True))
        for j in range(46):
            px, py = (j * 97 + t * -130) % (W + 80) - 40, (j * 211 + t * 1150) % (S - 20)
            lin(c, [(px, py), (px - 9, py + 40)], 4, 0xAA6FA8D6)
        for j, (cx, cy, z) in enumerate(((W * .2, S - 870, 1.9), (W * .78, S - 820, 2.2), (W * .5, S - 940, 1.6))):
            nube(c, cx + 12 * sin(t + j), cy, z, 0xFF7D8AA3)
        if rel < .5:
            bx, by = W * (.24 if int(t / 2.6) % 2 else .8), S - 800
            lin(c, [(bx, by), (bx - 42, by + 130), (bx + 14, by + 138), (bx - 46, by + 330)], 15, 0xFFFFE04A)
            lin(c, [(bx, by), (bx - 42, by + 130), (bx + 14, by + 138), (bx - 46, by + 330)], 4, 0xFFFFFFFF)
    elif nombre == "gas":
        for j in range(16):
            q = (t * .16 + j * .0625) % 1
            px = (j * 173) % W + 46 * sin(t * .8 + j)
            c.drawCircle(px, S - 20 - q * 620, 46 + 90 * q, _pinta(1, (int(78 * sin(q * 3.14)) << 24) | 0x7E8F5A, True))
        for j in range(4):
            q = (t * .3 + j / 4) % 1
            px, py = W * (.14 + .24 * j), S - 80 - q * 420
            c.drawPath(_curva((px, py), (px + 42 * sin(t + j), py - 50), (px, py - 100)), _pinta(6, (int(170 * sin(q * 3.14)) << 24) | 0x6E7D4C))
    elif nombre == "trafico":
        for j, (n, y, v, l) in enumerate((("automobile", S - 22, -430, 230), ("bus", S - 40, -310, 290), ("motorcycle", S - 10, -560, 170))):
            px = W + 200 - (t * -v + j * 640) % (W + 700)
            ico(c, n, px, y + 3 * sin(t * 30 + j), l)
            for q in range(3):
                lin(c, [(px + l * .6 + q * 22, y - 20 + q * 20), (px + l * .6 + 90 + q * 30, y - 20 + q * 20)], 5, 0x99FFFFFF)
    elif nombre == "salpica":
        ico(c, "pot of food", x + 290, S - 290 + 5 * sin(t * 22), 230, 1, 4 * sin(t * 17))
        for j in range(9):
            q = (t * .9 + j / 9) % 1
            dx = -60 - 34 * j % 250
            c.drawOval(skia.Rect.MakeXYWH(x + 280 + dx * q, S - 380 - 300 * q + 420 * q * q, 15, 21), _pinta(1, 0xFFF08A3C if j % 2 else 0xFF5BB8F5, True))
        for j in range(3):
            q = (t * .6 + j / 3) % 1
            c.drawPath(_curva((x + 250 + j * 36, S - 400 - q * 130), (x + 276 + j * 36, S - 430 - q * 130), (x + 250 + j * 36, S - 462 - q * 130)), _pinta(7, (int(190 * (1 - q)) << 24) | 0x888888))
    elif nombre == "microbios":
        for j in range(8):
            a = j * .785 + t * .5
            ico(c, "microbe", x + (250 + 26 * sin(t * 2 + j)) * math.cos(a), cabeza + 170 + 240 * sin(a), 80 + 20 * (j % 3), 1, 20 * sin(t * 2 + j), min(1, max(0, t - j * .12) * 2))


SUCESOS = ("ninguno", "caida", "caida_frenada", "objeto_cae", "derrame", "fuego", "electricidad", "idea", "dinero", "estres", "corazon",
           "crecimiento", "engranajes", "alerta", "microbios", "mosquitos", "sol", "tormenta", "gas", "trafico", "salpica")
