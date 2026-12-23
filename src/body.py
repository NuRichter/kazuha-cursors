"""Kazuha's body, clothes and props, in figure space.

Figure space is head space carried down: the chin is at y 150 and the
soles touch y 546 when he stands. Negative x is the left of the picture,
which is his right side: white short sleeve, sword, maple charm. Positive
x is his left side: the long maple sleeve and the gold crescent.
"""
import math
import numpy as np
from shapely import affinity
from shapely.geometry import box, Polygon
from vec import poly, strand, line, ell, U, M, hexc, curve, INK, soften

SKIN = hexc('FFF1E7')
SKIN_SH = hexc('F6D5C6')
WHITE = hexc('FBF8F4')
WHITE_SH = hexc('DCD6D2')
RED = hexc('C8382B')
RED_DK = hexc('8F2620')
BLACK = hexc('2E2426')
BLACK_HI = hexc('4A3C3E')
HAKAMA = hexc('4C2C29')
HAKAMA_LO = hexc('6E2C27')
TIGHTS = hexc('B8312B')
TIGHTS_SH = hexc('8E2420')
BOOT = hexc('2A1E1F')
ROPE = hexc('E3CFA6')
GOLD = hexc('E9C77E')
GOLD_DK = hexc('B98F4A')
ORANGE = hexc('F5AE66')
ORANGE_LO = hexc('EE8446')
LEAF = hexc('E2462F')
LEAF_DK = hexc('B0302A')
LEAF_LT = hexc('F2774A')
GREEN = hexc('8CC56A')
GREEN_DK = hexc('5E9A45')
STEEL = hexc('E8EEF2')
STEEL_SH = hexc('B9C4CC')
VISION = hexc('9FE3E8')

LW = 9
LT = 4.5
HAND = 1.15   # hands a little big: steadier and a bit more boyish


# ---------- maple leaf ----------

def maple(x=0, y=0, r=30, rot=0, lobes=7):
    """Acer palmatum leaf, stem pointing down when rot is 0."""
    if lobes == 7:
        tips = [(-90, 1.0), (-44, 0.93), (2, 0.8), (-136, 0.93), (-182, 0.8), (46, 0.5), (134, 0.5)]
    else:
        tips = [(-90, 1.0), (-36, 0.9), (-144, 0.9), (22, 0.62), (158, 0.62)]
    tips.sort()
    n = len(tips)
    pts = []
    for i, (a, rr) in enumerate(tips):
        a2 = tips[(i + 1) % n][0] + (360 if i == n - 1 else 0)
        half = min((a2 - a), (a - tips[i - 1][0]) % 360) / 2
        # one lobe: broad in the middle, a few small teeth, a sharp tip
        prof = [(0.36, 0.62), (0.55, 0.78), (0.7, 0.66), (0.83, 0.42), (0.93, 0.2)]
        left = []
        for f, wd in prof:
            left.append((a - half * wd, rr * f))
        for k, (aa, rad) in enumerate(left):
            pts.append((aa, rad, 1))
            if 0 < k < len(left) - 1:
                pts.append((aa + half * 0.06, rad * 0.95, 1))
        pts.append((a, rr, 1))
        for k, (f, wd) in enumerate(reversed(prof)):
            aa, rad = a + half * wd, rr * f
            if 0 < k < len(prof) - 1:
                pts.append((aa - half * 0.06, rad * 1.04, 1))
            pts.append((aa, rad, 1))
        mid = (a + a2) / 2
        pts.append((mid, 0.27, 1))
    xy = [(math.cos(math.radians(aa)) * rad, math.sin(math.radians(aa)) * rad) for aa, rad, _ in pts]
    g = Polygon(xy).buffer(0.015, join_style=1).buffer(0)
    stem = strand([(0, 0.15), (0.03, 0.55), (0.1, 0.72)], [0.09, 0.07, 0.05])
    g = U(g, stem)
    g = affinity.scale(g, r, r, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def maple_veins(x, y, r, rot=0):
    out = []
    for a in (-90, -44, -136, 0, -180):
        aa = math.radians(a + rot)
        out.append(line([(x, y), (x + math.cos(aa) * r * 0.62, y + math.sin(aa) * r * 0.62)], max(r * 0.045, 1.2), smooth=False))
    return U(*out)


def draw_maple(c, X, x, y, r, rot=0, fill=LEAF, w=None, veins=True, alpha=1.0, lo=None):
    g = maple(x, y, r, rot)
    sc = X.scale
    w = min(LW * 0.7, max(r * 0.16, 2.2 / max(sc, 0.05))) if w is None else w
    c.ink(X.g(g), w)
    hi = LEAF_LT if fill == LEAF else fill
    lo = lo or (LEAF_DK if fill == LEAF else fill)
    a = math.radians(rot - 90)
    p0 = X.p(x + math.cos(a) * r, y + math.sin(a) * r)
    p1 = X.p(x - math.cos(a) * r * 0.6, y - math.sin(a) * r * 0.6)
    c.grad(X.g(g), [(0, hi), (0.55, fill), (1, lo)], p0, p1, alpha)
    if veins and r * sc > 3:
        c.fill(X.g(maple_veins(x, y, r, rot).intersection(g)), LEAF_DK if fill == LEAF else hexc('C2402C'), 0.55 * alpha)


def green_leaf(x, y, r, rot=0):
    g = poly([(0, -1.0, 1), (0.42, -0.35), (0.38, 0.3), (0, 0.72, 1), (-0.38, 0.3), (-0.42, -0.35)])
    g = affinity.scale(g, r, r, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def draw_green_leaf(c, X, x, y, r, rot=0):
    g = green_leaf(x, y, r, rot)
    c.part(X.g(g), GREEN, LW * 0.6)
    a = math.radians(rot - 90)
    c.fill(X.g(line([(x - math.cos(a) * r * 0.6, y - math.sin(a) * r * 0.6),
                     (x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8)], max(r * 0.08, 2), smooth=False)), GREEN_DK)


# ---------- arms ----------

def hand(kind='rest', x=0, y=0, rot=0, s=1.0):
    """Small mitten hand. Returns geometry in place."""
    if kind == 'fist':
        g = ell(0, 0, 17, 15)
    elif kind == 'open':
        g = U(ell(0, 2, 17, 15), strand([(-4, -6), (-6, -24)], [11, 9], cap=True),
              strand([(6, -6), (8, -22)], [10, 8], cap=True), strand([(-14, 0), (-24, -10)], [9, 8], cap=True))
    elif kind == 'flat':
        g = U(ell(0, 0, 15, 17), strand([(0, -8), (0, -30)], [24, 20], cap=True))
    else:
        g = U(ell(0, 0, 16, 15), strand([(8, 2), (16, 10)], [10, 8], cap=True))
    g = affinity.scale(g, s * HAND, s * HAND, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def white_arm(c, X, S, E, W, hk='rest', hrot=0, glove=True, hand_on=True, front=True):
    """His right arm: puffy white short sleeve, bandaged forearm, glove.

    front True draws the forearm over the sleeve (arm bent toward us).
    """
    dx, dy = E[0] - S[0], E[1] - S[1]
    L = math.hypot(dx, dy) + 1e-9
    ux, uy = dx / L, dy / L
    cuffp = (S[0] + ux * min(L, 46), S[1] + uy * min(L, 46))
    # a soft bell: snug at the shoulder, flared at the cuff
    sl = soften(U(strand([(S[0] - ux * 8, S[1] - uy * 8), cuffp], [48, 62]),
                  ell(S[0], S[1], 25, 25)), 6)

    def sleeve():
        c.part(X.g(sl), WHITE, LW)
        sh = sl.difference(affinity.translate(sl, -ux * 0 - 9, 0))
        c.fill(X.g(sh.buffer(-1)), WHITE_SH)
        nx, ny = -uy, ux
        c.fill(X.g(line([(cuffp[0] - nx * 26 - ux * 8, cuffp[1] - ny * 26 - uy * 8),
                         (cuffp[0] + nx * 26 - ux * 8, cuffp[1] + ny * 26 - uy * 8)], 6, smooth=False).intersection(sl.buffer(-2))), RED)

    def fore():
        up = strand([cuffp, E], [26, 25], cap=True)
        fa = strand([E, W], [25, 23], cap=True)
        c.part(X.g(U(up, fa)), SKIN, LW)
        ex, ey = W[0] - E[0], W[1] - E[1]
        LL = math.hypot(ex, ey) + 1e-9
        vx, vy = ex / LL, ey / LL
        nx, ny = -vy, vx
        for t_ in (0.2, 0.42):
            px, py = E[0] + ex * t_, E[1] + ey * t_
            c.fill(X.g(line([(px - nx * 12, py - ny * 12), (px + nx * 12 + vx * 6, py + ny * 12 + vy * 6)], 2.8, smooth=False).intersection(fa)), WHITE_SH)
        if glove:
            g0 = (W[0] - vx * 18, W[1] - vy * 18)
            gl = strand([g0, (W[0] - vx * 2, W[1] - vy * 2)], [28, 27])
            c.part(X.g(gl), RED, LT)
            c.fill(X.g(strand([g0, (g0[0] + vx * 6, g0[1] + vy * 6)], [28, 28]).intersection(gl)), BLACK)
        if hand_on:
            h = hand(hk, W[0], W[1], hrot)
            c.part(X.g(h), SKIN, LW * 0.8)

    if front:
        sleeve()
        fore()
    else:
        fore()
        sleeve()


def sleeve_geom(S, E, W, hang=110, width=46, out=(1, 0), swing=0.0):
    """Long maple sleeve: a tube over the arm plus cloth that hangs from the forearm."""
    tube = strand([S, E, W], [width, width * 1.15, width * 1.4], cap=True)
    fore = strand([E, W], [width * 1.15, width * 1.4], cap=True)
    low = affinity.scale(fore, 1.25, 1.0, origin=W)
    low = affinity.translate(low, swing * hang, hang)
    drape = U(fore, low).convex_hull
    g = U(tube, drape).buffer(6, join_style=1).buffer(-6)
    # cuff line across the hanging end
    x0, y0, x1, y1 = low.bounds
    ca = (x0 + 4, y1 - 14)
    cb = (x1 - 4, y1 - 14)
    return g, np.array(ca), np.array(cb)


def draw_sleeve(c, X, S, E, W, hang=110, width=46, out=(1, 0), swing=0.0, hand_kind=None, hrot=0, hand_at=None):
    g, ca, cb = sleeve_geom(S, E, W, hang, width, out, swing)
    c.ink(X.g(g), LW)
    x0, y0, x1, y1 = g.bounds
    c.grad(X.g(g), [(0, ORANGE), (1, ORANGE_LO)], X.p(0, y0), X.p(0, y1))
    # black wave shape on the upper half
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.33
    wv = U(ell(cx + 6, cy, (x1 - x0) * 0.36, (y1 - y0) * 0.17, 20),
           strand([(cx - 20, cy + 10), (cx + 4, cy + 40), (cx + 30, cy + 50)], [26, 16, 0]))
    wv = wv.intersection(g.buffer(-2))
    c.fill(X.g(wv), BLACK)
    c.fill(X.g(line([(cx - 10, cy - 6), (cx + 12, cy - 12), (cx + 20, cy + 2)], 4).intersection(wv)), GOLD_DK)
    # maple leaves on the lower half
    lv = []
    span = y1 - y0
    for fx, fy, rr, rot in ((0.35, 0.68, 0.13, -15), (0.72, 0.8, 0.11, 25), (0.5, 0.92, 0.09, 5), (0.82, 0.58, 0.08, -30)):
        lx, ly = x0 + (x1 - x0) * fx, y0 + span * fy
        lv.append((lx, ly, span * rr, rot))
    for lx, ly, rr, rot in lv:
        m = maple(lx, ly, rr, rot).intersection(g.buffer(-3))
        c.fill(X.g(m), LEAF)
        c.fill(X.g(maple_veins(lx, ly, rr, rot).intersection(m)), LEAF_DK, 0.6)
    # dark lining at the cuff
    cuff = g.intersection(box(-999, ca[1] + 2, 999, 999))
    c.fill(X.g(cuff), BLACK)
    c.fill(X.g(line([tuple(ca), tuple(cb)], 3.4, smooth=False).intersection(g)), ORANGE_LO)
    if hand_kind:
        hp = hand_at or W
        h = hand(hand_kind, hp[0], hp[1], hrot)
        c.part(X.g(h), SKIN, LW * 0.8)
    return g


def shoulder_guard(c, X, x, y, rot=0):
    g = affinity.rotate(poly([(-30, -16), (24, -22), (38, 0), (30, 30, 1), (-24, 26, 1), (-34, 4)]), rot, origin=(0, 0))
    g = affinity.translate(g, x, y)
    c.part(X.g(g), BLACK, LW)
    c.fill(X.g(line([(x - 24, y + 8), (x + 30, y + 4)], 3).intersection(g)), BLACK_HI)
    cr = affinity.translate(affinity.rotate(
        ell(0, 0, 20, 20).difference(ell(7, -5, 16, 16)), rot - 10, origin=(0, 0)), x - 2, y - 16)
    c.part(X.g(cr), GOLD, LT)


# ---------- torso ----------

def torso_geom():
    """Soft pear: sloped shoulders, no waist, the weight sits low."""
    return poly([(-72, 192), (-44, 180), (44, 180), (72, 192), (82, 236), (86, 286), (84, 314, 1), (-84, 314, 1),
                 (-86, 286), (-82, 236)])


def draw_torso(c, X, vision_back=False):
    neck = strand([(0, 132), (0, 192)], [56, 60])
    c.part(X.g(neck), SKIN, LW)
    c.fill(X.g(ell(0, 150, 34, 14).intersection(neck)), SKIN_SH)
    body = torso_geom()
    c.part(X.g(body), WHITE, LW)
    vest = poly([(22, 186, 1), (56, 182), (84, 196), (80, 252), (76, 314, 1), (-76, 314, 1), (-80, 266, 1), (-4, 238, 1)])
    c.fill(X.g(vest.intersection(body)), BLACK)
    c.fill(X.g(line([(22, 188), (-4, 238), (-80, 266)], LT, smooth=False).intersection(body.buffer(1))), INK)
    c.fill(X.g(line([(-40, 196), (-30, 250)], 3).intersection(body).difference(vest)), WHITE_SH)
    c.fill(X.g(line([(60, 200), (66, 260), (62, 300)], 3).intersection(vest)), BLACK_HI)
    # white sleeve shadow on the shirt
    collar = strand([(-36, 180), (0, 198), (36, 180)], [22, 26, 22])
    c.part(X.g(collar), RED, LT)
    c.fill(X.g(line([(-20, 190), (0, 214), (8, 192)], LT, smooth=False)), INK)
    # pompom and cord
    c.part(X.g(strand([(-14, 246), (-12, 274), (-8, 300)], [10, 9, 0])), RED, LT)
    knot = U(ell(-24, 248, 9, 6, -20), ell(-4, 248, 9, 6, 20))
    c.part(X.g(knot), RED, LT)
    c.part(X.g(ell(-14, 232, 14, 13)), WHITE, LT)
    c.fill(X.g(ell(-18, 228, 5, 4)), hexc('FFFFFF'))
    belt = poly([(-84, 300, 1), (84, 300, 1), (84, 324, 1), (-84, 324, 1)])
    c.part(X.g(belt), hexc('3B2A2A'), LW)
    c.fill(X.g(line([(-84, 312), (84, 312)], 4, smooth=False).intersection(belt)), ROPE)


def draw_back_bits(c, X, sword=True):
    """Things that sit behind the body: vest tail, sword sheath."""
    tail = poly([(56, 296), (92, 300), (112, 430, 1), (84, 448, 1), (62, 420)])
    c.part(X.g(tail), BLACK, LW)
    if sword:
        sh = strand([(-60, 306), (-104, 380), (-140, 450)], [20, 20, 18], cap=True)
        c.part(X.g(sh), BLACK, LW)
        c.fill(X.g(line([(-84, 345), (-96, 362)], 7, smooth=False).intersection(sh)), RED)


def draw_hilt(c, X, x=-58, y=300, rot=-34):
    T = X @ M.of(x, y, rot)
    tsuba = ell(0, 0, 20, 7)
    grip = strand([(0, -4), (0, -62)], [16, 14], cap=True)
    c.part(T.g(grip), BLACK, LW * 0.8)
    for k in range(4):
        yy = -12 - k * 13
        c.fill(T.g(line([(-7, yy), (7, yy - 7)], 4, smooth=False)), RED)
    c.part(T.g(ell(0, -64, 8, 5)), GOLD, LT)
    c.part(T.g(tsuba), GOLD, LT)


def draw_charm(c, X, x=-80, y=326, rot=0):
    c.fill(X.g(line([(x + 6, y - 4), (x, y + 22)], 3)), RED_DK)
    draw_maple(c, X, x - 2, y + 40, 22, rot - 8)
    draw_maple(c, X, x + 14, y + 30, 15, rot + 30)


# ---------- hakama, legs ----------

def draw_hakama(c, X, flare=1.0):
    g = poly([(-78, 318, 1), (78, 318, 1), (78 + 20 * flare, 424, 1), (60, 432), (4, 424, 1), (-4, 424, 1),
              (-60, 432), (-78 - 20 * flare, 424, 1)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, HAKAMA), (0.7, HAKAMA), (1, HAKAMA_LO)], X.p(0, 318), X.p(0, 432))
    pl = poly([(-6, 326, 1), (6, 326, 1), (14, 426, 1), (-14, 426, 1)])
    c.fill(X.g(pl.intersection(g)), TIGHTS)
    for x0, x1 in ((-6, -14), (6, 14), (-46, -60), (46, 60)):
        c.fill(X.g(line([(x0, 330), (x1, 424)], 3.4, smooth=False).intersection(g.buffer(-2))), INK)
    c.fill(X.g(maple(-52, 400, 9, 10)), LEAF)
    c.fill(X.g(line([(40, 398), (50, 390), (58, 400), (68, 392)], 3.2)), GOLD_DK)
    return g


def boot(x, y, flip=1, lift=0):
    g = poly([(-20, -46), (20, -46), (21, 0), (24 * flip + 6, 6), (26 * flip + 4, 16, 1),
              (-26 * flip + 4, 16, 1) if flip < 0 else (-22, 16, 1), (-22, 4)])
    return affinity.translate(g, x, y - lift)


def draw_leg(c, X, hip, foot, flip=1, lift=0, rot=0, knee=0):
    """Chibi leg from the hem down to the boot. flip points the toe, rot tips
    the foot (a resting foot stands on its toe), knee bows the shin sideways."""
    hx, hy = hip
    fx, fy = foot
    a = math.radians(rot)
    ax, ay = fx + 36 * math.sin(a), fy - 36 * math.cos(a)
    mid = ((hx + ax) / 2 + knee, (hy + ay) / 2)
    leg = strand([(hx, hy), mid, (ax, ay)], [32, 30, 28], cap=True)
    c.part(X.g(leg), TIGHTS, LW)
    c.fill(X.g(leg.difference(affinity.translate(leg, -8 * flip, 0))), TIGHTS_SH, 0.6)
    T = X @ M.of(fx, fy, rot, 1.08)
    g = poly([(-18, -40), (18, -40), (19, -4), (6 + 20 * flip, 1), (8 + 20 * flip, 12, 1), (-16 + 4 * flip, 12, 1),
              (-18, 0)])
    c.part(T.g(g), BOOT, LW)
    c.fill(T.g(box(-30, 5, 40, 14).intersection(g)).buffer(0), RED_DK)
    for yy in (-28,):
        c.fill(T.g(line([(-11, yy - 5), (11, yy + 5)], 3, smooth=False)), ROPE)
        c.fill(T.g(line([(-11, yy + 5), (11, yy - 5)], 3, smooth=False)), ROPE)
    c.fill(T.g(line([(-18, -40), (18, -40)], 6, smooth=False)), RED_DK)


def draw_vision_back(c, X, x=0, y=212):
    c.part(X.g(strand([(x, y + 10), (x + 4, y + 70)], [14, 0])), RED, LT)
    c.part(X.g(ell(x, y, 22, 22)), GOLD, LT)
    c.part(X.g(ell(x, y, 15, 15)), VISION, LT * 0.7)
    c.fill(X.g(ell(x - 5, y - 5, 5, 4)), hexc('FFFFFF'))


def draw_katana(c, X, x, y, rot=0, out=70, sheath=150, grip=66, shine=0.0):
    """Katana held level: grip to the left of the tsuba at (x, y), blade drawn
    out by `out`, then the sheath."""
    T = X @ M.of(x, y, rot)
    sh = strand([(out, 0), (out + sheath, 0)], [20, 18], cap=True)
    c.part(T.g(sh), BLACK, LW * 0.9)
    c.fill(T.g(line([(out + 40, -2), (out + 60, -2)], 7, smooth=False)), RED)
    c.fill(T.g(line([(out + 6, 0), (out + 6, 0.1)], 22, smooth=False)), GOLD_DK)
    if out > 4:
        bl = poly([(0, -7, 1), (out + 8, -7, 1), (out + 8, 8, 1), (0, 8, 1)])
        c.part(T.g(bl), STEEL, LT)
        c.fill(T.g(line([(4, 2), (out + 4, 2)], 2.4, smooth=False)), STEEL_SH)
        if shine > 0:
            c.fill(T.g(ell(shine * out, 0, 9, 5).intersection(bl)), hexc('FFFFFF'))
    gr = strand([(-grip, 0), (-4, 0)], [16, 17], cap=True)
    c.part(T.g(gr), BLACK, LW * 0.8)
    for k in range(4):
        xx = -12 - k * 13
        c.fill(T.g(line([(xx, -7), (xx - 7, 7)], 4, smooth=False)), RED)
    c.part(T.g(ell(-grip - 2, 0, 5, 8)), GOLD, LT)
    c.part(T.g(ell(0, 0, 7, 21)), GOLD, LT)


def cross_legged(c, X, boots=True):
    g = poly([(-78, 318, 1), (78, 318, 1), (118, 360), (136, 396), (112, 418), (40, 414), (0, 404), (-40, 414),
              (-112, 418), (-136, 396), (-118, 360)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, HAKAMA), (0.65, HAKAMA), (1, HAKAMA_LO)], X.p(0, 318), X.p(0, 418))
    c.fill(X.g(poly([(-6, 326, 1), (6, 326, 1), (10, 404, 1), (-10, 404, 1)]).intersection(g)), TIGHTS)
    for a, b in (((-6, 330), (-10, 402)), ((6, 330), (10, 402)), ((-56, 334), (-96, 406)), ((56, 334), (96, 406))):
        c.fill(X.g(line([a, b], 3.4, smooth=False).intersection(g.buffer(-2))), INK)
    if boots:
        for sx in (1, -1):
            T = X @ M.of(sx * 30, 424, sx * -78)
            b = poly([(-16, -34), (16, -34), (17, -2), (24, 2), (26, 12, 1), (-14, 12, 1), (-16, 0)])
            c.part(T.g(b), BOOT, LW)
            c.fill(T.g(b.intersection(box(-30, 5, 40, 14))), RED_DK)
            c.fill(T.g(line([(-16, -34), (16, -34)], 6, smooth=False)), RED_DK)


def draw_torso_back(c, X):
    body = poly([(-86, 196), (-56, 182), (56, 182), (86, 196), (82, 252), (78, 314, 1), (-78, 314, 1), (-82, 252)])
    c.part(X.g(body), BLACK, LW)
    c.fill(X.g(line([(0, 200), (0, 300)], 3).intersection(body)), BLACK_HI)
    collar = strand([(-36, 186), (0, 178), (36, 186)], [16, 18, 16])
    c.part(X.g(collar), RED, LT)
    belt = poly([(-80, 300, 1), (80, 300, 1), (80, 324, 1), (-80, 324, 1)])
    c.part(X.g(belt), hexc('3B2A2A'), LW)
    c.fill(X.g(line([(-80, 312), (80, 312)], 4, smooth=False).intersection(belt)), ROPE)


def sit_on_rock(c, X):
    """Seated, knees toward us, shins hanging over the rock."""
    for sx in (-1, 1):
        draw_leg(c, X, (sx * 34, 384), (sx * 40, 486), sx)
    g = poly([(-78, 318, 1), (78, 318, 1), (106, 362), (114, 392), (90, 404), (30, 400), (0, 394), (-30, 400),
              (-90, 404), (-114, 392), (-106, 362)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, HAKAMA), (0.65, HAKAMA), (1, HAKAMA_LO)], X.p(0, 318), X.p(0, 404))
    c.fill(X.g(poly([(-6, 326, 1), (6, 326, 1), (9, 396, 1), (-9, 396, 1)]).intersection(g)), TIGHTS)
    for a, b in (((-6, 330), (-9, 394)), ((6, 330), (9, 394)), ((-52, 334), (-80, 398)), ((52, 334), (80, 398))):
        c.fill(X.g(line([a, b], 3.4, smooth=False).intersection(g.buffer(-2))), INK)


def hug_knees(c, X):
    """Knees pulled up to the chest, for floating."""
    for sx in (-1, 1):
        T = X @ M.of(sx * 40, 470, 0)
        b = poly([(-18, -40), (18, -40), (19, -4), (6 + 20 * sx, 1), (8 + 20 * sx, 12, 1), (-16 + 4 * sx, 12, 1), (-18, 0)])
        shin = strand([(sx * 44, 300), (sx * 40, 440)], [40, 32], cap=True)
        c.part(X.g(shin), TIGHTS, LW)
        c.part(T.g(b), BOOT, LW)
        c.fill(T.g(b.intersection(box(-30, 5, 40, 14))), RED_DK)
        c.fill(T.g(line([(-18, -40), (18, -40)], 6, smooth=False)), RED_DK)
        knee = poly([(sx * 6, 286), (sx * 40, 262), (sx * 80, 280), (sx * 88, 340), (sx * 70, 372, 1), (sx * 10, 372, 1)])
        c.part(X.g(knee), HAKAMA, LW)
        c.fill(X.g(knee.intersection(box(-200, 352, 200, 380))), HAKAMA_LO)
