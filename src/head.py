"""Kazuha's head, drawn in head space.

Head space: the face spans x -150..150, the chin sits at y 150, the eyes
at y 42. The red streak and the ponytail are on his right side, which is
the left of the picture (negative x) when he faces us.
"""
from shapely import affinity
from shapely.geometry import box, LineString
import math
from vec import poly, strand, line, ell, U, M, hexc, INK, soften

HAIR = hexc('F4EDE4')
HAIR_SH = hexc('DCCDBF')
HAIR_BK = hexc('CDBCAE')
STREAK = [(0, hexc('F3874A')), (0.45, hexc('E2502F')), (1, hexc('B8352A'))]
SKIN = hexc('FFF1E7')
SKIN_SH = hexc('F6D5C6')
BLUSH = hexc('F7978D')
EYE = [(0, hexc('5E1B14')), (0.35, hexc('B5301E')), (0.75, hexc('E8582F')), (1, hexc('F6A05A'))]
PUPIL = hexc('43120E')
WHITE = hexc('FFFFFF')
MOUTH = hexc('A8322B')
TONGUE = hexc('F08A86')
SWEAT = hexc('CDEFFB')

EYE_Y = 46  # eyes sit below the middle of the head, which reads younger
LW = 9      # silhouette line in head space
LT = 4.5    # inner lines

FACE = [(-150, -60), (-149, 30), (-138, 88), (-104, 128), (-52, 150), (0, 156), (52, 150),
        (104, 128), (138, 88), (149, 30), (150, -60), (118, -150), (0, -175), (-118, -150)]

BACK = [(0, -200), (105, -185), (168, -125), (192, -40), (190, 40), (178, 110), (160, 150, 1),
        (140, 100), (120, 140, 1), (100, 95), (-100, 95), (-120, 140, 1), (-140, 100),
        (-160, 150, 1), (-178, 110), (-190, 40), (-192, -40), (-168, -125), (-105, -185)]

CAP = [(-184, -60), (-182, -130), (-132, -190), (-45, -214), (45, -214), (132, -190),
       (182, -130), (184, -60), (150, -84), (0, -104), (-150, -84)]

# back to front. each lock: spine, widths. Locks fan out from the crown and
# taper all the way, so the fringe reads as soft clumps, not a curtain.
BEHIND = [
    ([(-160, -86), (-192, -46), (-210, -6)], [44, 24, 0]),
    ([(160, -82), (190, -40), (206, 0)], [44, 24, 0]),
    ([(112, -178), (152, -180), (180, -158)], [36, 16, 0]),
    ([(-114, -176), (-152, -176), (-176, -152)], [34, 15, 0]),
]
LOCKS = [
    ([(-92, -124), (-112, -64), (-130, -16), (-150, 14)], [62, 46, 24, 0]),
    ([(88, -126), (110, -66), (130, -20), (152, 6)], [62, 46, 24, 0]),
    ([(-48, -128), (-58, -56), (-76, -6), (-100, 26)], [66, 50, 26, 0]),
    ([(42, -128), (54, -60), (70, -12), (94, 14)], [64, 48, 24, 0]),
    ([(16, -118), (26, -62), (36, -22), (50, -4)], [42, 30, 14, 0]),
    ([(-12, -126), (-8, -56), (2, 4), (18, 42)], [60, 46, 24, 0]),
    ([(140, -100), (164, -22), (172, 58), (162, 122), (144, 156)], [64, 56, 42, 22, 0]),
    ([(-140, -100), (-162, -22), (-168, 58), (-158, 120), (-140, 160)], [64, 58, 46, 26, 0]),
]

STREAK_LOCK = ([(-58, -202), (-92, -142), (-116, -72), (-132, -14), (-144, 24)], [30, 48, 46, 28, 0])

TIP = 4.5   # hair ends are rounded, never needle sharp


def hs(spine, widths):
    """A lock of hair with a soft round end."""
    w = list(widths)
    if w[-1] == 0:
        w[-1] = TIP
    return strand(spine, w, tip=True)


def bend(spine, root, swing, curl=0.0):
    """Rotate a spine around root, more toward the tip: hair that trails."""
    out = []
    n = len(spine) - 1
    for i, (x, y) in enumerate(spine):
        u = i / n if n else 1
        a = math.radians(swing * (0.35 + 0.65 * u) + curl * u * u)
        dx, dy = x - root[0], y - root[1]
        out.append((root[0] + dx * math.cos(a) - dy * math.sin(a), root[1] + dx * math.sin(a) + dy * math.cos(a)))
    return out


TAIL = [
    ([(-112, 70), (-168, 108), (-200, 164), (-206, 214), (-196, 246)], [60, 58, 44, 22, 0]),
    ([(-124, 92), (-172, 146), (-178, 196), (-166, 226)], [40, 36, 20, 0]),
]


def eye_shapes(cx, cy, side, kind, look=(0, 0)):
    """Returns (white, iris_parts, lines) for one eye. side -1 is picture left."""
    lid = kind if isinstance(kind, (int, float)) else {'open': -30, 'soft': -22, 'calm': -12, 'wide': -42, 'sleepy': -2}[kind]
    o = side  # outer corner direction
    top = [(cx - 40 * o, cy + lid + 8), (cx - 10 * o, cy + lid - 2), (cx + 22 * o, cy + lid + 1),
           (cx + 40 * o, cy + lid + 9)]
    white = poly([(cx - 40 * o, cy + lid + 8), (cx - 10 * o, cy + lid - 2), (cx + 22 * o, cy + lid + 1),
                  (cx + 40 * o, cy + lid + 9), (cx + 38 * o, cy + 26), (cx + 22 * o, cy + 44),
                  (cx, cy + 48), (cx - 22 * o, cy + 44), (cx - 37 * o, cy + 24)])
    ix, iy = cx + look[0], cy + 6 + look[1]
    iris = ell(ix, iy, 31, 43).intersection(white)
    pupil = ell(ix, iy - 2, 13, 19).intersection(white)
    lidsh = white.intersection(box(cx - 60, cy - 80, cx + 60, cy + lid + 20))
    hi1 = ell(ix - 11 * o + 1, iy - 14, 10, 13).intersection(white.buffer(-2))
    hi2 = ell(ix + 12 * o, iy + 20, 5.5, 5.5).intersection(white.buffer(-2))
    lash = line(top, 10)
    flick = line([(cx + 36 * o, cy + lid + 8), (cx + 50 * o, cy + lid + 2), (cx + 56 * o, cy + lid - 6)], 7)
    low = line([(cx - 20 * o, cy + 47), (cx + 4 * o, cy + 49), (cx + 22 * o, cy + 44)], 3.2)
    return dict(white=white, iris=iris, pupil=pupil, lidsh=lidsh, hi=[hi1, hi2],
                lash=U(lash, flick), low=low, irisbox=(ix, iy))


LIDS = {'open': -30, 'soft': -22, 'calm': -12, 'wide': -42, 'sleepy': -2}


def lid_of(kind, shut):
    """Blink: lower the lid of an open eye kind. shut 0 is open, 1 is closed."""
    if shut <= 0.02 or kind not in LIDS:
        return kind
    if shut >= 0.72:
        return 'closed'
    return LIDS[kind] + (16 - LIDS[kind]) * shut / 0.72


def draw_eye(c, X, cx, cy, side, kind, look=(0, 0), sparkle=False):
    X = X @ M.about(cx, cy, 0, 1.1)   # bigger eyes, at least a quarter of the head
    if kind in ('closed', 'sleep'):
        o = side
        dy = 10 if kind == 'closed' else 18
        pts = [(cx - 34 * o, cy + dy), (cx - 4 * o, cy + dy + 15), (cx + 30 * o, cy + dy + 4)]
        c.fill(X.g(line(pts, 9)), INK)
        c.fill(X.g(line([(cx + 26 * o, cy + dy + 6), (cx + 42 * o, cy + dy + 2), (cx + 48 * o, cy + dy - 6)], 6)), INK)
        return
    if kind == 'happy':
        o = side
        pts = [(cx - 32 * o, cy + 22), (cx - 2 * o, cy + 2), (cx + 32 * o, cy + 20)]
        c.fill(X.g(line(pts, 10)), INK)
        return
    if kind == 'squeeze':
        o = side
        pts = [(cx - 30 * o, cy + 2), (cx + 18 * o, cy + 16), (cx - 30 * o, cy + 32)]
        c.fill(X.g(line(pts, 9, smooth=False)), INK)
        return
    e = eye_shapes(cx, cy, side, kind, look)
    c.fill(X.g(e['white']), WHITE)
    ix, iy = e['irisbox']
    a = X.p(ix, iy - 43)
    b = X.p(ix, iy + 43)
    c.grad(X.g(e['iris']), EYE, a, b)
    c.fill(X.g(e['pupil']), PUPIL, 0.85)
    c.fill(X.g(e['lidsh']), hexc('5E1B14'), 0.35)
    c.fill(X.g(e['iris'].boundary.buffer(1.6)).intersection(X.g(e['white'])), hexc('5E1B14'), 0.8)
    for h in e['hi']:
        c.fill(X.g(h), WHITE)
    if sparkle:
        c.fill(X.g(star(ix + 9 * side, iy - 4, 9)), WHITE)
    c.fill(X.g(e['lash']), INK)
    c.fill(X.g(e['low']), INK)


def star(x, y, r):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.28
        import math
        a = math.pi / 4 * k
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    return poly(pts)


def draw_mouth(c, X, kind, x=0, y=110):
    if kind == 'smile':
        c.fill(X.g(line([(x - 11, y - 2), (x, y + 4), (x + 11, y - 2)], 4.5)), INK)
    elif kind == 'tiny':
        c.fill(X.g(line([(x - 6, y + 1), (x + 6, y + 1)], 4)), INK)
    elif kind == 'cat':
        c.fill(X.g(line([(x - 14, y - 3), (x - 7, y + 4), (x, y - 1), (x + 7, y + 4), (x + 14, y - 3)], 4.2)), INK)
    elif kind == 'o':
        g = ell(x, y + 2, 7, 9)
        c.part(X.g(g), MOUTH, 3.2)
    elif kind == 'open':
        g = poly([(x - 15, y - 4, 1), (x + 15, y - 4, 1), (x + 9, y + 10), (x, y + 13), (x - 9, y + 10)])
        c.part(X.g(g), MOUTH, 3.4)
        c.fill(X.g(ell(x, y + 10, 8, 5).intersection(g)), TONGUE)
    elif kind == 'wavy':
        c.fill(X.g(line([(x - 16, y + 2), (x - 8, y - 3), (x, y + 2), (x + 8, y - 3), (x + 16, y + 2)], 4)), INK)
    elif kind == 'blow':
        c.part(X.g(ell(x + 2, y + 1, 5, 5)), MOUTH, 3)


def back_geom():
    return soften(poly(BACK), 9)


def draw_back(c, X):
    c.part(X.g(back_geom()), HAIR_BK, LW)


TAIL_ROOT = (-112, 74)


def tail_geom(swing=0.0, curl=0.0):
    return U(*[hs(bend(s, TAIL_ROOT, swing, curl), w) for s, w in TAIL])


def draw_tail(c, X, swing=0.0, curl=0.0):
    """The ponytail. swing turns it around the tie, curl bends the tip more."""
    g = tail_geom(swing, curl)
    c.part(X.g(g), HAIR_SH, LW)
    c.fill(X.g(g.difference(affinity.translate(g, 10, -4))), HAIR_BK)
    c.fill(X.g(line(bend([(-120, 92), (-170, 140), (-182, 190)], TAIL_ROOT, swing, curl), LT).intersection(g.buffer(-3))), INK)
    band = strand([(-128, 62), (-102, 88)], [16, 16], cap=True)
    c.part(X.g(band), hexc('3A2626'), 4)


def face_geom():
    return poly(FACE)


def locks(sway=0.0):
    """Front locks. The two long side locks and the streak trail with sway."""
    out = []
    for i, (s, w) in enumerate(LOCKS):
        if i >= 6:
            s = bend(s, s[0], sway * (1 if i == 6 else 1.15))
        out.append((s, w))
    return out


def streak(sway=0.0):
    s, w = STREAK_LOCK
    return hs(bend(s, s[1], sway * 0.6), w)


def front_geom(ahoge='up', sway=0.0):
    return U(poly(CAP), *[hs(s, w) for s, w in BEHIND + locks(sway)], streak(sway))


def ahoge_geom(kind='up', rot=0.0, s=1.0):
    g = _ahoge(kind)
    if s != 1.0:
        g = affinity.scale(g, s, s, origin=(0, -200))
    if rot:
        g = affinity.rotate(g, rot, origin=(0, -204))
    return g


def _ahoge(kind):
    if kind == 'heart':
        a = hs([(0, -206), (-14, -244), (-40, -262), (-58, -246), (-50, -222), (0, -180)], [16, 13, 11, 10, 8, 0])
        b = hs([(2, -206), (16, -244), (42, -262), (60, -246), (52, -222), (4, -184)], [16, 13, 11, 10, 8, 0])
        return U(a, b)
    if kind == 'droop':
        return hs([(0, -206), (10, -236), (34, -246), (52, -228)], [16, 12, 8, 0])
    if kind == 'spring':
        return hs([(0, -206), (2, -258), (14, -296), (30, -310)], [16, 13, 8, 0])
    return hs([(0, -206), (6, -246), (26, -276), (54, -282), (66, -266)], [14, 11, 9, 6, 0])


def draw_face(c, X, ex):
    face = face_geom()
    c.part(X.g(face), SKIN, LW)
    fr = front_geom(sway=ex.get('sway', 0.0))
    # shade under the fringe
    sh = affinity.translate(fr, 4, 16).intersection(face)
    c.fill(X.g(sh), SKIN_SH)
    look = ex.get('look', (0, 0))
    kind = ex.get('eyes', 'soft')
    kinds = kind if isinstance(kind, tuple) else (kind, kind)
    tx = ex.get('turn', 0) * 26
    shut = ex.get('blink', 0)
    kinds = tuple(lid_of(k, shut) for k in kinds)
    draw_eye(c, X, -66 + tx, EYE_Y, -1, kinds[0], look, ex.get('sparkle', False))
    draw_eye(c, X, 66 + tx, EYE_Y, 1, kinds[1], look, ex.get('sparkle', False))
    b = ex.get('blush', 0.55)
    if b:
        for sx in (-1, 1):
            c.fill(X.g(ell(92 * sx + tx * 0.8, 92, 31, 15).intersection(face)), BLUSH, b)
    if ex.get('lines'):
        for sx in (-1, 1):
            for k in range(3):
                x = 80 * sx + (k - 1) * 15 + tx * 0.8
                c.fill(X.g(line([(x + 5, 84), (x - 5, 100)], 3.4)), hexc('E26A63'))
    draw_mouth(c, X, ex.get('mouth', 'smile'), x=tx)
    if ex.get('sweat'):
        x, y = ex['sweat'] if isinstance(ex['sweat'], tuple) else (152, -6)
        d = poly([(x, y - 26, 1), (x + 12, y - 2), (x + 13, y + 8), (x, y + 16), (x - 13, y + 8), (x - 12, y - 2)])
        c.part(X.g(d), SWEAT, 3.6)
        c.fill(X.g(ell(x - 4, y + 4, 3.5, 5)), WHITE)


def _lock(c, X, g, fill, zone_y=-74, grad=None):
    edge = g.boundary.buffer(LT / 2).intersection(box(-400, zone_y, 400, 400))
    c.fill(X.g(edge), INK)
    if grad:
        c.grad(X.g(g), *grad)
    else:
        c.fill(X.g(g), fill)
    sh = g.difference(affinity.translate(g, -11, -3)).intersection(box(-400, zone_y + 14, 400, 400))
    c.fill(X.g(sh.buffer(-1)), HAIR_SH if not grad else hexc('9E2A22'), 0.9 if not grad else 0.5)


def draw_front(c, X, ex):
    sway = ex.get('sway', 0.0)
    g = front_geom(sway=sway)
    c.ink(X.g(g), LW)
    for s, w in BEHIND:
        c.fill(X.g(hs(s, w)), HAIR)
    c.fill(X.g(poly(CAP)), HAIR)
    for s, w in locks(sway):
        _lock(c, X, hs(s, w), HAIR)
    st = streak(sway)
    stops = [(0, HAIR), (0.16, hexc('F08048')), (0.5, hexc('E04E2E')), (1, hexc('B53229'))]
    _lock(c, X, st, None, zone_y=-150, grad=(stops, X.p(-58, -202), X.p(-131, 30)))
    hi = strand([(-120, -150), (-40, -184), (40, -184), (120, -150)], [6, 16, 16, 6]).intersection(g).difference(st)
    c.fill(X.g(hi), WHITE, 0.75)
    a = ahoge_geom(ex.get('ahoge', 'up'), ex.get('ahoge_rot', 0.0), ex.get('ahoge_s', 1.0))
    c.part(X.g(a), HAIR, LW * 0.75)


def draw_head(c, X, ex=None, tail=True, back=True):
    ex = ex or {}
    tx = ex.get('turn', 0)
    if tail:
        draw_tail(c, X @ M.of(-tx * 10, 0), ex.get('tail', 0.0), ex.get('curl', 0.0))
    if back:
        draw_back(c, X @ M.of(-tx * 6, 0))
    draw_face(c, X, ex)
    draw_front(c, X @ M.of(tx * 9, 0), ex)


def draw_head_back(c, X, glance=1.0, eye='happy', blush=0.8):
    """Back of the head, turned so his right cheek, eye and blush peek out on
    the right of the picture."""
    g = glance
    fx = 120 + 50 * g
    face = poly([(fx - 120, -120), (fx + 20, -150), (fx + 86, -60), (fx + 92, 30), (fx + 76, 100), (fx + 40, 140),
                 (fx - 20, 150), (fx - 120, 120)])
    c.part(X.g(face), SKIN, LW)
    ex, ey = fx + 46, 40
    if eye == 'happy':
        c.fill(X.g(line([(ex - 22, ey + 12), (ex, ey - 6), (ex + 22, ey + 8)], 9)), INK)
    else:
        c.fill(X.g(line([(ex - 20, ey + 10), (ex + 2, ey + 18), (ex + 22, ey + 10)], 9)), INK)
    c.fill(X.g(ell(fx + 50, 94, 26, 13).intersection(face)), BLUSH, blush)
    for k in range(3):
        x = fx + 36 + k * 13
        c.fill(X.g(line([(x + 4, 86), (x - 4, 100)], 3.2)), hexc('E26A63'))
    c.fill(X.g(line([(fx + 60, 122), (fx + 70, 126)], 4)), INK)
    hair = poly([(0, -206), (110, -186), (168, -128), (184, -40), (176, 50), (158, 120), (130, 156, 1), (104, 128),
                 (66, 160, 1), (34, 124), (0, 150, 1), (-36, 124), (-70, 160, 1), (-110, 130), (-140, 156, 1),
                 (-170, 120), (-190, 50), (-194, -40), (-172, -128), (-110, -186)])
    side = strand([(150, -110), (196, -30), (210, 60), (196, 140)], [60, 56, 40, 0])
    tail = U(strand([(-6, 96), (-10, 170), (4, 236), (16, 268)], [74, 68, 46, 0]),
             strand([(14, 110), (36, 180), (46, 232)], [46, 36, 0]))
    c.part(X.g(tail), HAIR, LW)
    c.fill(X.g(tail.difference(affinity.translate(tail, -12, 0))), HAIR_SH)
    c.part(X.g(U(hair, side)), HAIR, LW)
    c.fill(X.g(U(hair, side).difference(affinity.translate(U(hair, side), -16, -12)).intersection(box(-400, -40, 400, 400))), HAIR_SH)
    for pts in ([(-10, -170), (-24, -40), (-34, 112)], [(-96, -150), (-140, -30), (-150, 100)], [(80, -160), (120, -40), (124, 100)]):
        c.fill(X.g(line(pts, LT * 0.8).intersection(U(hair, side).buffer(-6))), INK)
    hi = strand([(-120, -150), (-40, -186), (60, -184), (130, -150)], [6, 16, 16, 6]).intersection(hair)
    c.fill(X.g(hi), WHITE, 0.75)
    st = strand([(60, -200), (130, -150), (176, -70), (200, 20), (200, 96)], [24, 44, 48, 36, 0])
    c.ink(X.g(st), LT)
    stops = [(0, HAIR), (0.2, hexc('F08048')), (0.55, hexc('E04E2E')), (1, hexc('B53229'))]
    c.grad(X.g(st), stops, X.p(60, -200), X.p(200, 96))
    band = strand([(-30, 100), (26, 100)], [18, 18], cap=True)
    c.part(X.g(band), hexc('3A2626'), 4)
    c.part(X.g(ahoge_geom()), HAIR, LW * 0.75)
