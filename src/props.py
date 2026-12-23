"""Small things Kazuha holds, sits on, or looks at."""
import math
from shapely import affinity
from shapely.geometry import box
from vec import poly, strand, line, ell, U, M, hexc, INK
import body as B

NAVY = hexc('2B3160')
NAVY_HI = hexc('3E4787')
LAV = hexc('ABBAE5')
LAV_DK = hexc('7C88C4')
CREAM = hexc('FFF7E8')
CREAM_SH = hexc('EADFC8')
STONE = hexc('CFC5BA')
STONE_SH = hexc('ABA092')
STONE_WARM = hexc('F4C9A0')
TEA = hexc('9CC46A')
WIND = hexc('7FD3BD')
WIND_HI = hexc('E9FBF5')
PINK = hexc('F48A97')
PINK_DK = hexc('D9586C')
GRAY = hexc('BFC4CC')

LW = 9
LT = 4.5


def heart(x, y, r, rot=0):
    g = poly([(0, 0.95, 1), (-0.95, -0.05), (-0.85, -0.6), (-0.45, -0.85), (0, -0.5, 1),
              (0.45, -0.85), (0.85, -0.6), (0.95, -0.05)])
    g = affinity.scale(g, r, r, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def draw_heart(c, X, x, y, r, rot=0, alpha=1.0):
    g = heart(x, y, r, rot)
    c.ink(X.g(g), LT * 1.1)
    c.fill(X.g(g), PINK, alpha)
    c.fill(X.g(ell(x - r * 0.42, y - r * 0.42, r * 0.2, r * 0.14, -30)), hexc('FFFFFF'), 0.9 * alpha)


def draw_note(c, X, x, y, r, rot=0, pair=False):
    T = X @ M.of(x, y, rot, r / 30)
    if pair:
        g = U(ell(-16, 22, 11, 8, -20), ell(16, 16, 11, 8, -20),
              strand([(-7, 20), (-7, -24)], [5, 5]), strand([(25, 14), (25, -30)], [5, 5]),
              poly([(-9, -28, 1), (27, -34, 1), (27, -22, 1), (-9, -16, 1)]))
    else:
        g = U(ell(0, 18, 12, 9, -20), strand([(9, 15), (9, -28)], [5, 5]),
              strand([(9, -28), (20, -18), (22, -6)], [8, 5, 2]))
    c.ink(T.g(g), LT)
    c.fill(T.g(g), hexc('F28A5B'))


def draw_z(c, X, x, y, r, alpha=1.0):
    T = X @ M.of(x, y, -8, r / 20)
    g = line([(-12, -14), (12, -14), (-12, 14), (12, 14)], 7, smooth=False)
    c.ink(T.g(g), LT * 0.8)
    c.fill(T.g(g), hexc('F6B07C'), alpha)


def draw_sparkle(c, X, x, y, r, col=hexc('FFE7A8'), rot=0):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.3
        a = math.pi / 4 * k + math.radians(rot)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    g = poly(pts)
    c.ink(X.g(g), LT * 0.8)
    c.fill(X.g(g), col)


def draw_sweat(c, X, x, y, r=1.0):
    T = X @ M.of(x, y, 0, r)
    d = poly([(0, -26, 1), (12, -2), (13, 8), (0, 16), (-13, 8), (-12, -2)])
    c.part(T.g(d), hexc('CDEFFB'), 3.6)
    c.fill(T.g(ell(-4, 4, 3.5, 5)), hexc('FFFFFF'))


def wind(c, X, pts, w=10, alpha=1.0):
    """A soft stroke of wind, no outline: mint with a white core."""
    c.fill(X.g(strand(pts, [w * 0.2, w, w * 0.8, 0])), WIND, alpha)
    c.fill(X.g(strand(pts, [0, w * 0.4, w * 0.3, 0])), WIND_HI, alpha)


def swirl(c, X, x, y, r, turns=1.4, rot=0, w=9, alpha=1.0):
    pts = []
    n = 14
    for k in range(n):
        u = k / (n - 1)
        a = math.radians(rot) + u * turns * 2 * math.pi
        rr = r * (1 - 0.65 * u)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    wind(c, X, pts, w, alpha)


def hat(x, y, r=1.0, rot=0):
    """The Wanderer's wide hat. Returns parts in place."""
    T = M.of(x, y, rot, r)
    brim = ell(0, 0, 150, 40)
    crown = poly([(-66, 6), (-62, -36), (-40, -66), (0, -76), (40, -66), (62, -36), (66, 6)])
    band = poly([(-66, -10), (66, -10), (66, 6), (-66, 6)]).intersection(crown.buffer(1))
    veil = poly([(-148, 4), (-140, 40), (-110, 74, 1), (-60, 88), (0, 92), (60, 88), (110, 74, 1), (140, 40), (148, 4), (0, 36)])
    return dict(brim=T.g(brim), crown=T.g(crown), band=T.g(band), veil=T.g(veil), T=T)


def draw_hat(c, X, x, y, r=1.0, rot=0, veil=True, under=False):
    h = hat(x, y, r, rot)
    T = h['T']
    if veil:
        c.fill(X.g(h['veil']), LAV, 0.5)
        for k in range(-3, 4):
            c.fill(X.g(T.g(line([(k * 36, 30), (k * 32, 84)], 2.4, smooth=False)).intersection(h['veil'])), LAV_DK, 0.5)
        c.fill(X.g(h['veil'].boundary.buffer(2.0 * r)), LAV_DK, 0.75)
    c.ink(X.g(U(h['brim'], h['crown'])), LW)
    c.fill(X.g(h['brim']), NAVY)
    c.fill(X.g(T.g(ell(0, 10, 132, 26)).intersection(h['brim'])), hexc('20254A'))
    c.fill(X.g(T.g(ell(0, -6, 150, 40).difference(ell(0, 4, 146, 36))).intersection(h['brim'])), NAVY_HI)
    c.fill(X.g(h['crown']), NAVY)
    c.fill(X.g(T.g(strand([(-44, -46), (-18, -64), (14, -68)], [6, 11, 4]))), NAVY_HI)
    c.fill(X.g(h['band']), LAV)
    c.fill(X.g(h['band'].boundary.buffer(1.6 * r)), INK)
    for k in (-1, 1):
        c.fill(X.g(T.g(line([(k * 112, 24), (k * 118, 70)], 3, smooth=False))), B.GOLD_DK)
        c.part(X.g(T.g(ell(k * 118, 76, 7, 9))), LAV, LT * 0.7)
    c.part(X.g(T.g(U(ell(42, -2, 10, 10), ell(56, 4, 7, 7)))), B.GOLD, LT)


def cup(x, y, r=1.0, rot=0):
    T = M.of(x, y, rot, r)
    body = poly([(-24, -26, 1), (24, -26, 1), (21, 16), (14, 26, 1), (-14, 26, 1), (-21, 16)])
    rim = ell(0, -26, 24, 7)
    tea = ell(0, -26, 19, 5)
    band = body.intersection(box(-30, -6, 30, 4))
    return T, body, rim, tea, band


def draw_cup(c, X, x, y, r=1.0, rot=0):
    T, body, rim, tea, band = cup(x, y, r, rot)
    c.ink(X.g(T.g(U(body, rim))), LT * 1.2)
    c.fill(X.g(T.g(body)), CREAM)
    c.fill(X.g(T.g(body.difference(affinity.translate(body, -8, 0)))), CREAM_SH)
    c.fill(X.g(T.g(band)), B.LEAF)
    c.fill(X.g(T.g(rim)), CREAM)
    c.fill(X.g(T.g(tea)), TEA)


def steam(c, X, x, y, t=0.0, alpha=0.8):
    for k, dx in enumerate((-8, 10)):
        ph = t * 2 * math.pi + k * 2.1
        pts = [(x + dx + 6 * math.sin(ph + j * 1.3), y - j * 16) for j in range(5)]
        c.fill(X.g(strand(pts, [2, 7, 7, 5, 0])), GRAY, alpha)


def draw_stone(c, X, x, y, w=150, h=46):
    g = poly([(x - w, y + 6), (x - w * 0.86, y - h * 0.7), (x - w * 0.3, y - h), (x + w * 0.4, y - h * 0.92),
              (x + w * 0.92, y - h * 0.5), (x + w, y + 8), (x + w * 0.6, y + h * 0.5, 1), (x - w * 0.7, y + h * 0.5, 1)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, STONE_WARM), (0.45, STONE), (1, STONE_SH)], X.p(x, y - h), X.p(x, y + h * 0.5))
    c.fill(X.g(strand([(x - w * 0.6, y - h * 0.62), (x - w * 0.1, y - h * 0.82), (x + w * 0.4, y - h * 0.7)], [6, 10, 3])),
           hexc('FFFFFF'), 0.5)
    return g


def draw_book(c, X, x, y, r=1.0, rot=0, open_=0.0):
    """Book held up, back cover toward us."""
    T = X @ M.of(x, y, rot, r)
    cov = poly([(-64, -42, 1), (64, -42, 1), (64, 42, 1), (-64, 42, 1)])
    c.part(T.g(cov.buffer(6, join_style=1)), hexc('7E2B2A'), LW)
    c.fill(T.g(line([(0, -46), (0, 46)], 5, smooth=False)), hexc('5A1E1E'))
    for sx in (-1, 1):
        c.fill(T.g(poly([(sx * 6, -40), (sx * 60, -40), (sx * 60, -34), (sx * 6, -34)])), CREAM)
    B.draw_maple(c, T, 32, 4, 17, 10, w=3)
    c.fill(T.g(line([(-50, -8), (-16, -8)], 3, smooth=False)), B.GOLD)
    c.fill(T.g(line([(-50, 6), (-24, 6)], 3, smooth=False)), B.GOLD)


def tanzaku_pen(ink):
    """Where the brush is, in strip space, when `ink` of the poem is written."""
    cols = [(12, -70, 58), (0, -78, 74), (-12, -64, 46)]
    left = max(ink, 0.0) * sum(L for _, _, L in cols)
    for cx, y0, L in cols:
        if left <= L:
            return cx, y0 + left
        left -= L
    return cols[-1][0], cols[-1][1] + cols[-1][2]


def draw_tanzaku(c, X, x, y, r=1.0, rot=0, ink=1.0, heart_on=True, alpha=1.0, heart_s=1.0):
    T = X @ M.of(x, y, rot, r)
    g = poly([(-26, -96, 1), (26, -96, 1), (26, 96, 1), (-26, 96, 1)])
    c.part(T.g(g), CREAM, LW * 0.8)
    c.fill(T.g(g.difference(g.buffer(-6))), hexc('E77B5E'))
    c.fill(T.g(line([(0, -108), (0, -96)], 3, smooth=False)), B.RED)
    # three short lines of a haiku, written top to bottom
    cols = [(12, -70, 58), (0, -78, 74), (-12, -64, 46)]
    total = sum(L for _, _, L in cols)
    left = ink * total
    for cx, y0, L in cols:
        if left <= 0:
            break
        l = min(L, left)
        left -= l
        pts = [(cx, y0)] + [(cx + 2 * math.sin(k), y0 + l * k / 4) for k in range(1, 5)]
        c.fill(T.g(strand(pts, [3, 6, 5, 6, 3])), INK, alpha)
    if heart_on and ink >= 1 and heart_s > 0.05:
        draw_heart(c, T, -12, 2, 9 * heart_s, alpha=alpha)


def draw_brush(c, X, x, y, r=1.0, rot=0):
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, -70), (0, 0)], [10, 10], cap=True)), hexc('C9A46B'), LT)
    c.fill(T.g(line([(-5, -50), (5, -50)], 3, smooth=False)), B.RED_DK)
    tip = poly([(-7, 0), (7, 0), (5, 14), (0, 26, 1), (-5, 14)])
    c.part(T.g(tip), INK, LT * 0.6)


def draw_blade(c, X, x, y, L, rot, shine=0.0):
    """Steel blade from the tsuba outward, length L."""
    T = X @ M.of(x, y, rot)
    g = poly([(0, -6, 1), (L - 14, -6), (L, 0, 1), (L - 14, 7), (0, 7, 1)])
    c.part(T.g(g), B.STEEL, LT)
    c.fill(T.g(line([(4, 2), (L - 16, 2)], 2.4, smooth=False)), B.STEEL_SH)
    if shine > 0:
        sx = shine * L
        c.fill(T.g(ell(sx, 0, 10, 4).intersection(g)), hexc('FFFFFF'))


def draw_bubble(c, X, x, y, r, alpha=1.0):
    for k, (dx, dy, rr) in enumerate(((-r * 1.15, r * 1.25, r * 0.16), (-r * 0.85, r * 0.95, r * 0.26))):
        c.part(X.g(ell(x + dx, y + dy, rr)), hexc('FFFFFF'), LT * 0.8)
    g = U(ell(x, y, r, r * 0.8), ell(x - r * 0.55, y + r * 0.15, r * 0.55), ell(x + r * 0.6, y + r * 0.12, r * 0.55),
          ell(x, y - r * 0.55, r * 0.6))
    c.part(X.g(g), hexc('FFFFFF'), LT * 1.1)
    return g


def draw_bowl(c, X, x, y, r=1.0, rot=0):
    """Matcha bowl held in both hands."""
    T = X @ M.of(x, y, rot, r)
    body = poly([(-50, -20, 1), (50, -20, 1), (44, 6), (30, 26), (0, 32), (-30, 26), (-44, 6)])
    foot = poly([(-20, 26, 1), (20, 26, 1), (18, 38, 1), (-18, 38, 1)])
    rim = ell(0, -20, 50, 12)
    tea = ell(0, -20, 42, 8)
    c.ink(T.g(U(body, foot, rim)), LT * 1.3)
    c.fill(T.g(foot), hexc('C9A980'))
    c.grad(T.g(body), [(0, hexc('F7EBD6')), (1, hexc('D9BE96'))], T.p(0, -20), T.p(0, 32))
    c.fill(T.g(body.difference(affinity.translate(body, -12, 0))), hexc('CDB28A'), 0.6)
    B.draw_maple(c, T, -14, 6, 12, 15, w=2.4)
    c.fill(T.g(rim), hexc('F7EBD6'))
    c.fill(T.g(rim.boundary.buffer(1.8)), INK)
    c.fill(T.g(tea), hexc('8DBF5A'))
    c.fill(T.g(ell(-10, -22, 18, 4)), hexc('C2E39A'))


W_HAIR = hexc('2C3157')
W_HAIR_HI = hexc('4A5390')
W_EYE = [(0, hexc('2E2C6E')), (0.6, hexc('5D62C9')), (1, hexc('A9B4F0'))]


def draw_wanderer_peek(c, X, x, y, r=1.0, rot=0, look=(-6, 0), lid=-6, blush=0.6):
    """Just the top of the Wanderer's head and his eyes, peeking in."""
    T = X @ M.of(x, y, rot, r)
    face = ell(0, 40, 120, 104)
    c.part(T.g(face), hexc('FFF0E6'), LW)
    for sx in (-1, 1):
        cx, cy = sx * 50, 52
        white = ell(cx, cy + 4, 30, 30).intersection(box(cx - 40, cy + lid, cx + 40, cy + 60))
        c.fill(T.g(white), hexc('FFFFFF'))
        iris = ell(cx + look[0], cy + 10 + look[1], 22, 30).intersection(white)
        c.grad(T.g(iris), W_EYE, T.p(cx, cy - 16), T.p(cx, cy + 40))
        c.fill(T.g(ell(cx + look[0] - 7, cy + 2, 6, 7).intersection(white)), hexc('FFFFFF'))
        c.fill(T.g(line([(cx - 32, cy + lid + 2), (cx, cy + lid - 3), (cx + 32, cy + lid + 2)], 8)), INK)
        c.fill(T.g(ell(cx + sx * 16, cy + 46, 22, 10)), hexc('F7978D'), blush)
    hair = U(poly([(-128, 20), (-120, -60), (-70, -104), (0, -116), (70, -104), (120, -60), (128, 20), (100, 0),
                   (60, 34, 1), (34, 0), (0, 30, 1), (-30, 0), (-62, 34, 1), (-100, 0)]),
             strand([(-110, -20), (-128, 50), (-118, 110)], [44, 36, 0]),
             strand([(110, -20), (128, 50), (118, 110)], [44, 36, 0]))
    c.part(T.g(hair), W_HAIR, LW)
    c.fill(T.g(strand([(-80, -70), (-20, -96), (50, -90)], [6, 12, 4])), W_HAIR_HI)
    draw_hat(c, T, 0, -96, 0.95, -4)
