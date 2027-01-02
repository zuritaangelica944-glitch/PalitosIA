"""El lápiz que hace los dibujos. Cada cuadro se apunta dónde va la punta y al final se pinta encima de todo."""
import skia


def _p(color, w=0):
    return skia.Paint(AntiAlias=True, Color=color, Style=skia.Paint.kStroke_Style if w else skia.Paint.kFill_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)


class Lapiz:
    def __init__(self):
        self.nuevo()

    def nuevo(self):
        self.mejor = None  # (prioridad, x, y, tamaño)

    def _apuntar(self, c, prioridad, x, y, z):
        if z > .02 and (self.mejor is None or prioridad >= self.mejor[0]):
            q = c.getTotalMatrix().mapXY(x, y)
            self.mejor = (prioridad, q.x(), q.y(), z)

    def dibuja(self, c, x, y, avance):
        if avance < 1:
            self._apuntar(c, 3, x, y, min(1, avance / .07))
        else:  # terminó: se retira
            k = (avance - 1) / .22
            self._apuntar(c, 1, x + 150 * k, y + 90 * k, 1 - k * k)

    def escribe(self, c, x, y, z=1.0):
        self._apuntar(c, 2, x, y, z)

    def pintar(self, c, W, H):
        if not self.mejor:
            return
        _, x, y, z = self.mejor
        inv = skia.Matrix()
        m = c.getTotalMatrix()
        if not m.invert(inv):
            return
        q = inv.mapXY(x, y)
        u = min(W, H) / 1080 * z
        c.save()
        c.translate(q.x(), q.y())
        c.rotate(38)
        c.scale(u, u)
        sombra = skia.Path()
        sombra.addRoundRect(skia.Rect.MakeXYWH(-12, -246, 50, 236), 14, 14)
        c.save()
        c.translate(12, 6)
        c.drawPath(sombra, _p(0x1E000000))
        c.restore()

        def poli(pts, color, borde=5):
            p = skia.Path()
            p.moveTo(*pts[0])
            for a in pts[1:]:
                p.lineTo(*a)
            p.close()
            c.drawPath(p, _p(color))
            if borde:
                c.drawPath(p, _p(0xFF111111, borde))
        g = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-21, -268, 42, 46), 14, 14)
        c.drawRRect(g, _p(0xFFF59AA5))
        c.drawRRect(g, _p(0xFF111111, 5))
        poli([(-21, -58), (-21, -218), (21, -218), (21, -58)], 0xFFFFC928, 0)
        poli([(-21, -58), (-21, -218), (-8, -218), (-8, -58)], 0xFFFFDE73, 0)
        poli([(8, -58), (8, -218), (21, -218), (21, -58)], 0xFFF0AE12, 0)
        poli([(-21, -58), (-21, -218), (21, -218), (21, -58)], 0, 5)
        poli([(-22, -236), (22, -236), (22, -214), (-22, -214)], 0xFFC4CAD2)
        poli([(0, 0), (-21, -58), (-7, -51), (7, -51), (21, -58)], 0xFFF3D6A8)
        poli([(0, 0), (-7.5, -21), (7.5, -21)], 0xFF222222, 2)
        c.restore()


lapiz = Lapiz()
