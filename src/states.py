"""Cursor frames: the drawn pose, then its pointer symbol on top.

The figure comes from poses.py, painted fresh for each frame. The symbol is the
hand drawn mark from art/, and it moves with what he is doing: the arrow
catches the light, the ring turns, the sand runs, the resize arrows breathe
with the wind.
"""

import math

import numpy as np

from engine import (C, CORAL, INK, M, MINT, PEACH, R, TAU, WHITE, Sym, bump, ease, hold, over, poly_mask,
                    ribbon, ribbon_poly, seg, sm, solid, wave)
import poses
from vec import M as Mat

# org: where the canvas starts, in cell pixels. hot: the pixel that clicks.
RIG = dict(
    normal=((95, 13), (106.5, 22.5)),
    help=((102, 10), (117, 26)),
    working=((100, 13), (144.8, 56.6)),
    busy=((100, 10), (134.8, 56.6)),
    precision=((95, 13), (138.4, 57.9)),
    text=((92, 13), (122.4, 59.4)),
    handwriting=((104, 13), (118.4, 21.8)),
    unavailable=((104, 10), (145.9, 54.6)),
    vertical=((86.5, 11.8), (230.4, 155.6)),
    horizontal=((92, 22), (235.9, 165.9)),
    diagonal1=((90.7, 11.5), (234.6, 155.4)),
    diagonal2=((90.8, 11.3), (234.8, 155.3)),
    move=((90, 14), (233.8, 158.0)),
    alternate=((96, 14), (107.8, 24.0)),
    link=((100, 10), (112.0, 23.8)),
    extra=((96, 13.5), (106.6, 24.4)),
)
FRAMES = poses.FRAMES
CENTRED = ("vertical", "horizontal", "diagonal1", "diagonal2", "move")


class Scene:
    def __init__(self, n):
        self.n = n
        self.org, h = RIG[n]
        self.hothere = h
        self.sym = Sym(n, self.org)
        self.hot0 = self.hot = (h[0] - self.org[0], h[1] - self.org[1])
        self.centred = n in CENTRED
        self.memo = (None, None)

    def figure(self, t):
        """The pose itself. Painted once per frame and reused for every symbol size."""
        if self.memo[0] != t:
            L = poses.Layers(R, R, 1)
            V = Mat.of(-self.org[0] * M, -self.org[1] * M, 0, M)
            act = poses.render(self.n, L, V, t)
            self.memo = (t, (L.b.premul(), L.f.premul(), L.t.premul(), act))
        return self.memo[1]

    def frame(self, t, opt=1.0):
        # The symbol grows away from the corner, so it never leaves the canvas.
        sh = (0.0, 0.0)
        if not self.centred:
            sh = tuple((opt - 1) * max(v - 8, 0) for v in self.hot0)
        self.sym.shift = sh
        self.hot = (self.hot0[0] + sh[0], self.hot0[1] + sh[1])
        b, f, top, act = self.figure(t)
        B, F, T = b.copy(), f.copy(), top.copy()
        getattr(self, "s_" + self.n)(t, act, B, F, T, opt)
        return B, F, T

    # ---------- symbols, one per pose ----------
    def s_normal(self, t, a, B, F, T, o):
        c = 1 + 0.04 * bump(t, 0.43, 0.06)
        self.sym.draw(F, 0, piv=self.hothere, sx=c, shine=seg(t, 0.86, 1.0), opt=o)

    def s_help(self, t, a, B, F, T, o):
        h = max(bump(t, 0.42, 0.06), bump(t, 0.92, 0.06))
        self.sym.draw(
            F, 0, piv=(139, 91), rot=5.0 * wave(t, 2), sy=1 - 0.08 * h, sx=1.0,
            dx=(139 - self.hothere[0]) * (o - 1) + 5 * (o - 1), dy=(91 - self.hothere[1]) * (o - 1),
            tcol=PEACH, ta=0.6 * h, opt=o,
        )

    def s_working(self, t, a, B, F, T, o):
        cx, cy = self.hot
        for k in range(12):
            an = TAU * k / 12 - TAU / 4
            d = ((2 * t * 12 - k) % 12) / 12
            v = (1 - d) ** 1.8
            r = 27.8 * o
            Lh, W = (7.4 + 1.6 * v) * o, (4.9 + 1.5 * v) * o
            w, s, m = np.array(WHITE), np.array(CORAL), np.array((1.0, 0.70, 0.40))
            col = w * (1 - v / 0.55) + s * v / 0.55 if v < 0.55 else s * (1 - (v - 0.55) / 0.45) + m * (v - 0.55) / 0.45

            def cap(Lh, W):
                q = np.linspace(-math.pi / 2, math.pi / 2, 9)
                pts = [(math.sin(i) * W, -Lh + W - math.cos(i) * W) for i in q]
                pts += [(math.sin(i) * W, Lh - W + math.cos(i) * W) for i in q[::-1]]
                c, k2 = math.cos(an + TAU / 4), math.sin(an + TAU / 4)
                bx, by = cx + r * math.cos(an), cy + r * math.sin(an)
                return [(bx + x * c - y * k2, by + x * k2 + y * c) for x, y in pts]

            over(F, solid(poly_mask([cap(Lh, W)]), INK))
            over(F, solid(poly_mask([cap(Lh - 2.5 * o, max(W - 2.5 * o, 0.9))]), tuple(col)))

    def s_busy(self, t, a, B, F, T, o):
        f = seg(t, 0.84, 0.96)
        glass(F, *self.hot, sand=seg(t, 0, 0.84), rot=180 * ease(f) if f < 1 else 180, flow=t * 12,
              o=o * (1 - 0.30 * math.sin(math.pi * f)))

    def s_precision(self, t, a, B, F, T, o):
        k = ease(seg(t, 0.46, 0.58))
        hit = bump(t, 0.52, 0.08)
        self.sym.draw(F, 0, piv=self.hothere, rot=90 * k if k < 1 else 0, sx=1 + 0.07 * hit, tcol=PEACH,
                      ta=0.85 * hit, opt=o)

    def s_text(self, t, a, B, F, T, o):
        c = 0.5 + 0.5 * math.cos(TAU * 2 * t)
        self.sym.draw(F, 0, piv=self.hothere, sy=1 + 0.035 * c, tcol=PEACH, ta=0.5 * float(sm(c, 0.3, 1)), opt=o)

    def s_handwriting(self, t, a, B, F, T, o):
        wr = hold(t, 0.05, 0.08, 0.52, 0.55)
        self.sym.draw(F, 0, piv=self.hothere, rot=6 * wave(t, 12) * wr, shine=seg(t, 0.62, 0.82), opt=o)

    def s_unavailable(self, t, a, B, F, T, o):
        sh = a.get("shake", 0.0)
        al = abs(sh)
        self.sym.draw(F, 0, piv=self.hothere, dx=2.4 * sh, sx=1 + 0.06 * al, tcol=(0.93, 0.25, 0.22), ta=0.7 * al,
                      opt=o)

    def s_vertical(self, t, a, B, F, T, o):
        self.push(F, T, t, o)

    def s_horizontal(self, t, a, B, F, T, o):
        self.push(F, T, t, o)

    def s_diagonal1(self, t, a, B, F, T, o):
        self.push(F, T, t, o)

    def s_diagonal2(self, t, a, B, F, T, o):
        self.push(F, T, t, o)

    def s_move(self, t, a, B, F, T, o):
        self.push(F, T, t, o, n=1, am=6, phase=lambda x, y: -((math.atan2(y, x) / TAU + 0.25) % 1))

    def s_alternate(self, t, a, B, F, T, o):
        self.sym.draw(F, 0, piv=self.hothere, sx=1 + 0.05 * bump(t, 0.47, 0.1),
                      rot=-3 * wave(t, 3) * bump(t, 0.50, 0.16), shine=seg(t, 0.80, 0.97), opt=o)

    def s_link(self, t, a, B, F, T, o):
        ck = bump(t, 0.18, 0.05)
        self.sym.draw(F, 0, piv=self.hothere, sx=1 - 0.12 * ck, tcol=PEACH, ta=0.9 * ck + 0.35 * a.get("love", 0),
                      shine=seg(t, 0.30, 0.50), opt=o)

    def s_extra(self, t, a, B, F, T, o):
        self.sym.draw(F, 0, piv=self.hothere, sx=1 + 0.06 * bump(t, 0.60, 0.08), tcol=PEACH,
                      ta=0.55 * (0.7 + 0.3 * wave(t, 5)), shine=seg(t, 0.62, 0.80), opt=o)

    def reach(self, i, vx, vy):
        """How far part i sticks out from its centre along (vx, vy), in cell pixels."""
        q = self.sym.parts[i]
        key = ("reach", i)
        if key not in q:
            ys, xs = np.nonzero(q["im"][..., 3] > 0.1)
            q[key] = float(((xs / 4 + q["x0"] - q["cx"]) * vx + (ys / 4 + q["y0"] - q["cy"]) * vy).max())
        return q[key]

    # Resize family: the arrows push outward and the wind runs ahead of them.
    def push(self, F, T, t, o, n=2, am=6.0, phase=None):
        for i, q in enumerate(self.sym.parts):
            vx, vy = q["cx"] - self.hothere[0], q["cy"] - self.hothere[1]
            Ln = math.hypot(vx, vy)
            vx /= Ln
            vy /= Ln
            u = (n * t + (phase(vx, vy) if phase else 0)) % 1
            k = ease(seg(u, 0, 0.30)) * (1 - ease(seg(u, 0.42, 0.95)))
            d = am * (k - 0.80)
            # On small cursors the arrow grows inward, so its tip never leaves the canvas.
            g = (1 + 0.07 * k) * (1 + (o - 1) * 0.7) - 1
            d -= g * self.reach(i, vx, vy)
            x, y = q["cx"] - self.org[0] + vx * d, q["cy"] - self.org[1] + vy * d
            al = ease(seg(u, 0.02, 0.2)) * float(1 - sm(u, 0.28, 0.6))
            for m, ln in ((-9, 13), (0, 19), (9, 13)):
                tl = 22 + 4 * (1 - al)
                P0 = np.array([x - vx * tl - vy * m, y - vy * tl + vx * m])
                P1 = P0 - np.array([vx, vy]) * ln * al
                g = np.linspace(0, 1, 10)[:, None]
                W = 3.0 * np.sin(np.pi * np.linspace(0.06, 0.94, 10))
                ribbon(T, P0 * (1 - g) + P1 * g, W, al, hi=False, ew=1.2)
            self.sym.draw(F, i, sx=1 + 0.07 * k, dx=vx * d, dy=vy * d, tcol=PEACH, ta=0.75 * k,
                          opt=1 + (o - 1) * 0.7)


def glass(L, cx, cy, sand, rot, flow, o):
    """Hourglass drawn from scratch: bulb profile w(y), sand volume solved by integration."""
    if rot >= 180:
        rot = 0
        sand = 0.0
    a = math.radians(rot)
    c, k = math.cos(a), math.sin(a)

    def X(Q):
        return [(cx + (x * c - y * k) * o, cy + (x * k + y * c) * o) for x, y in Q]

    H = 26.0
    y = np.linspace(0, H, 60)
    w = 2.2 + 15.2 * sm(y / H, 0.06, 0.80) * (1 - 0.10 * sm(y / H, 0.8, 1))

    def body(e):
        side = [(-(ww + e), -yy) for yy, ww in zip(y[::-1], w[::-1])]
        side += [(-(ww + e), yy) for yy, ww in zip(y, w)]
        return side + [(-x, yy) for x, yy in side[::-1]]

    over(L, solid(poly_mask([X(body(2.8))]), INK))
    over(L, solid(poly_mask([X(body(0))]), CORAL))
    cum = np.cumsum(w)
    cum /= cum[-1]
    full = 0.60
    top = np.interp(full * (1 - sand), cum, y)
    bot = np.interp(1 - full * sand, cum, y)
    i = y <= top
    W2 = w - 1.3
    if i.sum() > 2:
        dip = 3.2 * min(1, sand * 4) * min(1, top / 8)
        q = [(-ww, -yy) for yy, ww in zip(y[i], W2[i])]
        e = W2[i][-1]
        q += [(xx, -top + dip * (1 - abs(xx / e))) for xx in np.linspace(-e, e, 9)]
        q += [(ww, -yy) for yy, ww in zip(y[i][::-1], W2[i][::-1])]
        over(L, solid(poly_mask([X(q)]), INK))
    j = y >= bot
    if j.sum() > 1 and sand > 0.01:
        e = W2[j][0]
        pk = min(6.5, 14 * sand) * (1 - 0.25 * sand)
        q = [(xx, bot - pk * (1 - abs(xx / e)) + pk * 0.45) for xx in np.linspace(-e, e, 13)]
        q += [(ww, yy) for yy, ww in zip(y[j], W2[j])]
        q += [(-ww, yy) for yy, ww in zip(y[j][::-1], W2[j][::-1])]
        over(L, solid(poly_mask([X([(xx, min(yy, H)) for xx, yy in q])]), INK))
    if 0 < sand < 1 and rot == 0:
        q = [(-1.1, -2), (1.1, -2), (1.0, bot - 1), (-1.0, bot - 1)]
        over(L, solid(poly_mask([X(q)]), INK))
        for g in range(3):
            v = (flow + g / 3) % 1
            yy = 2 + (bot - 5) * v
            q = [(-1.0, yy), (0, yy - 1.6), (1.0, yy), (0, yy + 1.6)]
            over(L, solid(poly_mask([X(q)]), CORAL, 0.9))
    Q = [(-(ww - 3.6), -yy) for yy, ww in zip(y[30:54], w[30:54])]
    over(L, solid(poly_mask([X(ribbon_poly(Q, np.linspace(0.6, 2.4, len(Q))))]), WHITE, 0.85))
    for sg in (-1, 1):
        q = np.linspace(-math.pi / 2, math.pi / 2, 9)
        hw, hh, yy = 25.2, 4.4, sg * (H + 4.2)
        cap = [(hw - hh + math.cos(i) * hh, yy + math.sin(i) * hh) for i in q]
        cap += [(-hw + hh - math.cos(i) * hh, yy - math.sin(i) * hh) for i in q]
        over(L, solid(poly_mask([X(cap)]), INK))
        ya, yb = yy - 1.2 * sg - 0.6, yy - 1.2 * sg + 0.6
        q = [(-hw + 6, ya), (hw - 14, ya), (hw - 14, yb), (-hw + 6, yb)]
        over(L, solid(poly_mask([X(q)]), CORAL, 0.55))
