"""Small vector toolkit: smooth shapes, tapered strands, ink outlines.

Shapes are shapely geometry in canvas pixels. A Canvas paints them at a
higher resolution and shrinks the result, which gives clean edges.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity
from shapely.validation import make_valid

INK = (43, 29, 31)


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _cr(p0, p1, p2, p3, n):
    # centripetal Catmull-Rom between p1 and p2
    def tj(ti, a, b):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        return ti + max(d, 1e-6) ** 0.5
    t0 = 0.0
    t1 = tj(t0, p0, p1)
    t2 = tj(t1, p1, p2)
    t3 = tj(t2, p2, p3)
    t = np.linspace(t1, t2, n, endpoint=False)[:, None]
    p0, p1, p2, p3 = (np.array(p, float) for p in (p0, p1, p2, p3))
    a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
    a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
    a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
    b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
    b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
    return (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2


def curve(pts, n=14):
    """Open smooth curve through the points."""
    P = [tuple(p[:2]) for p in pts]
    if len(P) == 2:
        return np.array(P, float)
    ext = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1])] + P + \
          [(2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]
    out = [_cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], n) for i in range(1, len(ext) - 2)]
    out.append(np.array([P[-1]], float))
    return np.vstack(out)


def loop(pts, n=14):
    """Closed smooth outline. A point written as (x, y, 1) is a sharp corner."""
    sharp = [i for i, p in enumerate(pts) if len(p) > 2 and p[2]]
    P = [tuple(p[:2]) for p in pts]
    if not sharp:
        m = len(P)
        out = [_cr(P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m], n) for i in range(m)]
        return np.vstack(out)
    m = len(P)
    out = []
    for k, s in enumerate(sharp):
        e = sharp[(k + 1) % len(sharp)]
        run = []
        i = s
        while True:
            run.append(P[i])
            if i == e and len(run) > 1:
                break
            i = (i + 1) % m
            if i == e:
                run.append(P[i])
                break
        out.append(curve(run, n)[:-1])
    return np.vstack(out)


def poly(pts, n=14):
    g = Polygon(loop(pts, n))
    if not g.is_valid:
        g = make_valid(g)
    return g


def strand(spine, widths, n=10, cap=False, tip=False):
    """Tapered band along a smooth spine. widths are per spine point.

    cap rounds both ends. tip rounds only the far end, which keeps hair
    and cloth ends soft instead of needle sharp."""
    S = curve(spine, n)
    w = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(widths)), widths)
    d = np.gradient(S, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    L = S + nrm * w[:, None] / 2
    R = S - nrm * w[:, None] / 2
    g = Polygon(np.vstack([L, R[::-1]]))
    if not g.is_valid:
        g = make_valid(g)
    if cap:
        g = g.union(Point(S[0]).buffer(w[0] / 2)).union(Point(S[-1]).buffer(w[-1] / 2))
    elif tip and w[-1] > 0:
        g = g.union(Point(S[-1]).buffer(w[-1] / 2))
    return g.buffer(0)


def soften(g, r):
    """Round the convex corners of a shape by r."""
    return g.buffer(-r, join_style=1).buffer(r, join_style=1)


def line(pts, w, smooth=True):
    P = curve(pts) if smooth and len(pts) > 2 else np.array([p[:2] for p in pts], float)
    return LineString(P).buffer(w / 2, cap_style=1, join_style=1)


def ell(x, y, rx, ry=None, rot=0):
    g = affinity.scale(Point(x, y).buffer(1, 64), rx, ry if ry is not None else rx)
    return affinity.rotate(g, rot, origin=(x, y)) if rot else g


def U(*gs):
    gs = [g for g in gs if g is not None and not g.is_empty]
    return unary_union(gs) if gs else Polygon()


class M:
    """2D affine transform, applied to geometry and points."""

    def __init__(self, a=1, b=0, c=0, d=1, e=0, f=0):
        self.m = np.array([[a, b, e], [c, d, f], [0, 0, 1]], float)

    @staticmethod
    def of(x=0, y=0, rot=0, sx=1, sy=None):
        sy = sx if sy is None else sy
        r = math.radians(rot)
        co, si = math.cos(r), math.sin(r)
        t = M()
        t.m = np.array([[co * sx, -si * sy, x], [si * sx, co * sy, y], [0, 0, 1]], float)
        return t

    def __matmul__(self, o):
        t = M()
        t.m = self.m @ o.m
        return t

    def g(self, geom):
        a = self.m
        return affinity.affine_transform(geom, [a[0, 0], a[0, 1], a[1, 0], a[1, 1], a[0, 2], a[1, 2]])

    def p(self, x, y):
        v = self.m @ np.array([x, y, 1.0])
        return float(v[0]), float(v[1])

    @staticmethod
    def about(x, y, rot=0, sx=1, sy=None):
        """Rotate and scale around the point (x, y)."""
        return M.of(x, y) @ M.of(0, 0, rot, sx, sy) @ M.of(-x, -y)

    def inv(self):
        t = M()
        t.m = np.linalg.inv(self.m)
        return t

    @property
    def scale(self):
        return math.sqrt(abs(np.linalg.det(self.m[:2, :2])))


def _polys(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, (MultiPolygon, GeometryCollection)):
        out = []
        for g in geom.geoms:
            out += _polys(g)
        return out
    return []


class Canvas:
    def __init__(self, w, h, ss=2, bg=(0, 0, 0, 0)):
        self.w, self.h, self.ss = w, h, ss
        self.im = Image.new('RGBA', (w * ss, h * ss), bg)

    def _mask(self, geom):
        s = self.ss
        ps = _polys(geom)
        if not ps:
            return None, None
        x0, y0, x1, y1 = geom.bounds
        bx0 = max(int(math.floor(x0 * s)) - 2, 0)
        by0 = max(int(math.floor(y0 * s)) - 2, 0)
        bx1 = min(int(math.ceil(x1 * s)) + 2, self.w * s)
        by1 = min(int(math.ceil(y1 * s)) + 2, self.h * s)
        if bx1 <= bx0 or by1 <= by0:
            return None, None
        mk = Image.new('L', (bx1 - bx0, by1 - by0), 0)
        d = ImageDraw.Draw(mk)
        for p in ps:
            d.polygon([(x * s - bx0, y * s - by0) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors:
                d.polygon([(x * s - bx0, y * s - by0) for x, y in r.coords], fill=0)
        return mk, (bx0, by0)

    def fill(self, geom, color, alpha=1.0):
        mk, at = self._mask(geom)
        if mk is None:
            return
        if len(color) == 4:
            alpha *= color[3] / 255
        if alpha < 1:
            mk = mk.point(lambda v: int(v * alpha))
        layer = Image.new('RGBA', mk.size, tuple(color[:3]) + (255,))
        layer.putalpha(mk)
        self.im.alpha_composite(layer, at)

    def grad(self, geom, stops, p0, p1, alpha=1.0):
        """Linear gradient. stops: [(t, color), ...] from p0 to p1."""
        mk, at = self._mask(geom)
        if mk is None:
            return
        s = self.ss
        hh, ww = mk.size[1], mk.size[0]
        yy, xx = np.mgrid[0:hh, 0:ww].astype(float)
        xx = (xx + at[0]) / s
        yy = (yy + at[1]) / s
        vx, vy = p1[0] - p0[0], p1[1] - p0[1]
        t = ((xx - p0[0]) * vx + (yy - p0[1]) * vy) / (vx * vx + vy * vy + 1e-9)
        t = np.clip(t, 0, 1)
        ts = [a for a, _ in stops]
        rgb = np.stack([np.interp(t, ts, [c[i] for _, c in stops]) for i in range(3)], -1)
        a = np.asarray(mk, float) * alpha
        arr = np.dstack([rgb, a]).astype(np.uint8)
        self.im.alpha_composite(Image.fromarray(arr, 'RGBA'), at)

    def fade(self, alpha):
        """Draw a group at partial opacity: with c.fade(0.5): ... ink and fill fade together."""
        canvas = self

        class _Fade:
            def __enter__(self_):
                self_.keep = canvas.im
                canvas.im = Image.new('RGBA', self_.keep.size, (0, 0, 0, 0))
                return canvas

            def __exit__(self_, *exc):
                group, canvas.im = canvas.im, self_.keep
                box_ = group.getbbox()
                if box_ is None or alpha <= 0.004:
                    return False
                part = group.crop(box_)
                if alpha < 1:
                    a = part.getchannel('A').point(lambda v: int(v * alpha + 0.5))
                    part.putalpha(a)
                canvas.im.alpha_composite(part, box_[:2])
                return False

        return _Fade()

    def ink(self, geom, w, color=INK):
        if w > 0:
            self.fill(geom.buffer(w, join_style=1, resolution=8), color)

    def part(self, geom, color, w=9, inkc=INK):
        self.ink(geom, w, inkc)
        self.fill(geom, color)

    def stroke(self, pts, w, color=INK, smooth=True):
        self.fill(line(pts, w, smooth), color)

    def out(self):
        if self.ss == 1:
            return self.im.copy()
        return self.im.resize((self.w, self.h), Image.LANCZOS)

    def outline(self, w):
        """Thicken the outer silhouette: ink grows out from everything drawn so far."""
        import cv2
        a = (np.asarray(self.im.getchannel('A')) > 90).astype(np.uint8) * 255
        k = int(round(w * self.ss)) * 2 + 1
        a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        a = cv2.GaussianBlur(a, (0, 0), 0.6 * self.ss)
        under = Image.new('RGBA', self.im.size, INK + (255,))
        under.putalpha(Image.fromarray(a))
        under.alpha_composite(self.im)
        self.im = under

    def premul(self):
        """Premultiplied float RGBA array at output size."""
        a = np.asarray(self.out(), np.float32) / 255
        a[..., :3] *= a[..., 3:]
        return a
