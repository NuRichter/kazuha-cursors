"""The sixteen poses, drawn fresh for every frame.

Each pose has an act and a draw. The act says what the body does at time t
(0 to 1 around the loop). The draw paints it into three layers (back, figure,
top) through V, which maps cell pixels to output pixels.

A Rig turns the act into transforms for the pelvis, the chest and the head,
so a standing pose can take contrapposto: the hip over the standing leg rises
and the shoulders tip the other way. The ponytail, the ahoge, the side locks
and the long sleeve trail behind on damped springs. The springs are solved
over the whole loop at once, so the last frame flows into the first.
"""
import math
import numpy as np
from vec import Canvas, M, ell, line, strand, poly, U, hexc
import head as H
import body as B
import props as P

TAU = 2 * math.pi
S = 0.32          # figure units to cell pixels
SOLE = 524        # figure y of the soles when standing
GROUND = 290      # cell y of the floor
SH_W = (-76, 206)  # his right shoulder: white short sleeve
SH_M = (78, 206)   # his left shoulder: long maple sleeve

# frames in one loop, 50 ms each. Calm poses get room to breathe.
FRAMES = dict(normal=72, help=64, working=72, busy=80, precision=64, text=64, handwriting=72,
              unavailable=72, vertical=48, horizontal=48, diagonal1=64, diagonal2=52, move=60,
              alternate=68, link=64, extra=80)
# the moment of each loop that the still sheet shows
KEY = dict(normal=0.62, help=0.30, working=0.10, busy=0.66, precision=0.42, text=0.52, handwriting=0.64,
           unavailable=0.30, vertical=0.25, horizontal=0.10, diagonal1=0.50, diagonal2=0.20, move=0.20,
           alternate=0.62, link=0.42, extra=0.16)


# ---------------------------------------------------------------- timing

def sm(x, a=0.0, b=1.0):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def back(x, s=1.7):
    x = x - 1
    return 1 + (s + 1) * x ** 3 + s * x * x


def wrap(d):
    return (d + 0.5) % 1 - 0.5


def bump(t, c, w):
    d = abs(wrap(t - c)) / w
    return 0.0 if d >= 1 else (math.cos(math.pi * d) + 1) / 2


def hold(t, a, b, c, d):
    """Rises from a to b, stays, falls from c to d."""
    return sm(t, a, b) * (1 - sm(t, c, d))


def wave(t, k=1, o=0.0):
    return math.sin(TAU * (k * t + o))


def lilt(t, k=1, o=0.0):
    """A sway that lingers at both ends, the way a person sways."""
    x = TAU * (k * t + o)
    return math.sin(x + 0.32 * math.sin(2 * x))


def breath(t, k=1):
    """Slow in, quicker out: inhale takes 56 percent of the cycle."""
    t = (t * k) % 1
    if t < 0.56:
        return math.sin(math.pi * (t / 0.56 - 0.5))
    return math.sin(math.pi * (0.5 - (t - 0.56) / 0.44))


def blink(t, *cs, w=0.035):
    """Lid closes fast, rests a moment, opens a little slower."""
    v = 0.0
    for c in cs:
        d = wrap(t - c)
        if d < 0:
            v = max(v, 1 - sm(-d, w * 0.25, w * 0.8))
        else:
            v = max(v, 1 - sm(d, w * 0.5, w * 1.6))
    return v


def kick(t, t0, amp, T, hz=2.4, zeta=0.22):
    """A ring that dies away: a tap on a spring at t0."""
    dt = ((t - t0) % 1) * T
    w = TAU * hz
    return amp * math.exp(-zeta * w * dt) * math.sin(w * dt)


def lerp(a, b, u):
    return a + (b - a) * u


def mix(p, q, u):
    return tuple(a + (b - a) * u for a, b in zip(p, q))


# ---------------------------------------------------------------- rig

class Rig:
    """Pelvis, chest and head transforms for one frame, in figure space.

    hip tips the pelvis around the hip joint line, chest bends the torso at the
    belt, head tilts around the chin. br is the breath, -1 to 1: the chest
    rises a little and carries the head with it.
    """

    def __init__(self, X, hip=0.0, px=0.0, py=0.0, chest=0.0, head=0.0, hdx=0.0, hdy=0.0, br=0.0):
        self.X = X
        self.P = M.of(px, py) @ M.about(0, 330, hip)
        self.C = self.P @ M.about(0, 322, chest) @ M.about(0, 322, 0, 1 + 0.006 * br, 1 + 0.014 * br)
        self.H = self.C @ M.of(hdx, 150 + hdy) @ M.of(0, 0, head) @ M.of(0, -150)
        self.XP = X @ self.P
        self.XC = X @ self.C
        self.HX = X @ self.H

    def hip(self, x, y=412):
        return self.P.p(x, y)

    def chest_from_head(self, x, y):
        """A head space point, given in chest space: for hands on the face."""
        return (self.C.inv() @ self.H).p(x, y)

    def chest_from_pelvis(self, x, y):
        return (self.C.inv() @ self.P).p(x, y)


def head_back(f, HX, ex):
    tr = ex.get('turn', 0)
    H.draw_tail(f, HX @ M.of(-10 * tr, 0), ex.get('tail', 0.0), ex.get('curl', 0.0))
    H.draw_back(f, HX @ M.of(-6 * tr, 0))


def head_front(f, HX, ex):
    tr = ex.get('turn', 0)
    H.draw_face(f, HX, ex)
    H.draw_front(f, HX @ M.of(9 * tr, 0), ex)


def legs(c, R, left, right):
    """left and right are dicts: at (foot in figure space), flip, rot, knee."""
    for x, d in ((-32, left), (32, right)):
        B.draw_leg(c, R.X, R.hip(x), d['at'], d.get('flip', 1 if x > 0 else -1), rot=d.get('rot', 0), knee=d.get('knee', 0))


def white_arm(c, R, E, W, **k):
    B.white_arm(c, R.XC, SH_W, E, W, **k)


def sleeve(c, R, E, W, ph, hang=86, width=40, **k):
    B.draw_sleeve(c, R.XC, SH_M, E, W, hang=hang, width=width, swing=ph.get('swing', 0.0) + k.pop('swing', 0.0), **k)


def guard(c, R):
    B.shoulder_guard(c, R.XC, 80, 204)


def hand(c, X, kind, x, y, rot=0, s=1.0):
    c.part(X.g(B.hand(kind, x, y, rot, s)), B.SKIN, B.LW * 0.8)


def maple(c, X, x, y, r, rot=0, alpha=1.0, **k):
    if alpha < 0.99:
        with c.fade(alpha):
            B.draw_maple(c, X, x, y, r, rot, **k)
    else:
        B.draw_maple(c, X, x, y, r, rot, **k)


def faded(c, alpha, fn, *a, **k):
    if alpha <= 0.01:
        return
    if alpha < 0.99:
        with c.fade(alpha):
            fn(c, *a, **k)
    else:
        fn(c, *a, **k)


def merge(ex, ph):
    ex = dict(ex)
    for key in ('tail', 'curl', 'sway', 'ahoge_rot'):
        ex[key] = ex.get(key, 0.0) + ph.get(key, 0.0)
    return ex


def falling(u, p0, p1, swings=1.5, amp=16, spin=38):
    """A leaf on its way down: it slides side to side like a pendulum and
    tips into each swing, slowing at the turns."""
    y = lerp(p0[1], p1[1], u)
    x = lerp(p0[0], p1[0], u) + amp * math.sin(TAU * swings * u) * (1 - u * 0.6)
    rot = spin * math.cos(TAU * swings * u)
    return x, y, rot


# ---------------------------------------------------------------- 1 normal
# A maple leaf drifts down and settles on his ahoge. He winks at it. A breeze
# takes it away again.

def act_normal(t):
    T = FRAMES['normal'] * 0.05
    land = 0.42
    look = (0, 0)
    up = hold(t, 0.10, 0.20, 0.80, 0.90)
    look = (8 * up, -14 * up)
    away = hold(t, 0.80, 0.84, 0.90, 0.97)
    look = (look[0] + 10 * away, look[1] + 4 * away)
    wink = hold(t, 0.45, 0.48, 0.78, 0.81)
    eyes = ('closed', 'soft') if wink > 0.5 else 'soft'
    mouth = 'o' if 0.82 < t < 0.88 else 'smile'
    ex = dict(eyes=eyes, look=look, blush=0.55 + 0.25 * wink, mouth=mouth,
              blink=blink(t, 0.07, 0.93, w=0.03))
    ex['ahoge_rot'] = 7 * hold(t, land - 0.01, land + 0.03, 0.80, 0.84) + kick(t, land, 9, T) + kick(t, 0.81, -7, T)
    rig = dict(hip=-3.0 + 0.6 * lilt(t, 1, 0.05), px=6 + 1.6 * lilt(t, 1, 0.1), chest=5.5 + 1.2 * lilt(t, 1),
               head=-3.5 - 2.4 * up + 1.8 * lilt(t, 1, -0.08), br=breath(t))
    return dict(rig=rig, ex=ex)


def draw_normal(L, V, t, a, ph):
    X = V @ M.of(262, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-40, SOLE - 16), flip=1, rot=14, knee=-4), dict(at=(22, SOLE - 12), flip=1))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    sleeve(f, R, (96, 250), (98, 292), ph, hang=86, hand_kind='rest', hrot=-100, hand_at=(76, 316))
    guard(f, R)
    grip = R.chest_from_pelvis(-78, 270)
    white_arm(f, R, (-104, 250), grip, hk='fist', hrot=30)
    head_front(f, R.HX, ex)
    # the leaf
    Vi = V.inv()
    tip = (Vi @ R.HX).p(*rot_pt((46, -302), ex['ahoge_rot']))
    land = 0.42
    if t < land:
        u = seg(t, 0.03, land)
        x, y, r = falling(u, (350, 26), tip, 1.5, 14, 36)
        y = max(lerp(26, tip[1], ease(u) * 0.6 + u * 0.4) - 3 * math.sin(math.pi * u), 25)
        al = sm(u, 0.0, 0.16)
        maple(L.t, V, x, y, 12.5, r + 20, alpha=al)
    elif t < 0.82:
        maple(L.t, V, tip[0], tip[1] - 2, 12.5, 28 + ex['ahoge_rot'] * 0.8 + a['rig']['head'])
    else:
        u = seg(t, 0.82, 0.98)
        e = 1 - (1 - u) ** 2
        x = tip[0] + 64 * e
        y = max(tip[1] - 12 * e + 30 * u * u, 26)
        maple(L.t, V, x, y, 12.5, 28 + 420 * e, alpha=1 - sm(u, 0.55, 1))
    w = seg(t, 0.74, 0.90)
    if 0 < w < 1:
        gust(L.t, V, [(150, 52), (200, 36), (262, 28), (326, 26), (372, 34)], w, 0.42, 4.2)


def rot_pt(p, deg, o=(0, -204)):
    a = math.radians(deg)
    dx, dy = p[0] - o[0], p[1] - o[1]
    return o[0] + dx * math.cos(a) - dy * math.sin(a), o[1] + dx * math.sin(a) + dy * math.cos(a)


def gust(c, V, pts, head, span=0.45, w=4.0, alpha=0.9):
    """A stroke of wind running along pts (cell pixels). head goes 0 to 1 + span."""
    from vec import curve
    Q = curve(pts, 10)
    n = len(Q)
    a0, a1 = max(head - span, 0), min(head, 1)
    if a1 - a0 < 0.03:
        return
    i0, i1 = int(a0 * (n - 1)), max(int(a1 * (n - 1)), int(a0 * (n - 1)) + 2)
    sub = [tuple(q) for q in Q[i0:i1 + 1]]
    if len(sub) < 3:
        return
    k = len(sub)
    ws = [w * math.sin(math.pi * (j + 0.5) / k) ** 0.8 for j in range(k)]
    c.fill(V.g(strand(sub, ws)), P.WIND, alpha)
    c.fill(V.g(strand(sub, [x * 0.38 for x in ws])), P.WIND_HI, alpha)


# ---------------------------------------------------------------- 2 help
# He cups a hand to his ear and listens to the wind. Each time a gust reaches
# him he gives a small nod, as if it told him something.

def act_help(t):
    T = FRAMES['help'] * 0.05
    nods = [bump(t, c, 0.06) for c in (0.42, 0.92)]
    nod = max(nods)
    wide = max(hold(t, 0.40, 0.43, 0.50, 0.56), hold(t, 0.90, 0.93, 0.98, 1.0), hold(t, -0.1, 0.0, 0.0, 0.04))
    ex = dict(eyes='open' if wide > 0.5 else 'soft', look=(-12, -4 + 4 * nod), blush=0.55 + 0.15 * wide,
              mouth='smile' if wide > 0.5 else 'o', blink=blink(t, 0.24, 0.70, w=0.03))
    ex['ahoge_rot'] = kick(t, 0.42, -8, T) + kick(t, 0.92, -8, T) - 4 * wave(t, 2, 0.1)
    ex['tail'] = 4 * wave(t, 2, 0.2)
    rig = dict(hip=2.6 + 0.5 * lilt(t, 2), px=-6 + 1.2 * lilt(t, 2, 0.1), chest=-5.0 + 0.8 * lilt(t, 2),
               head=-9 + 1.6 * lilt(t, 2, -0.1) + 3 * nod, hdy=2.5 * nod, br=breath(t, 2))
    return dict(rig=rig, ex=ex)


def draw_help(L, V, t, a, ph):
    X = V @ M.of(268, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-24, SOLE - 12), flip=-1), dict(at=(42, SOLE - 16), flip=-1, rot=-14, knee=4))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    sleeve(f, R, (96, 250), (98, 292), ph, hang=86, hand_kind='rest', hrot=-100, hand_at=(76, 316))
    guard(f, R)
    head_front(f, R.HX, ex)
    ear = R.chest_from_head(-182, 34)
    white_arm(f, R, (-146, 200), (ear[0] + 6, ear[1] + 30), hand_on=False, front=False)
    hand(f, R.XC, 'open', ear[0] - 4, ear[1], -16 + 4 * wave(t, 2), 1.0)
    # wind that runs into his ear, twice a loop. A small leaf rides the first gust.
    path = [(146, 64), (164, 88), (190, 100), (210, 96), (220, 84)]
    from vec import curve
    Q = curve(path, 10)
    for k, c in enumerate((0.42, 0.92)):
        u = ((t - c + 0.26) % 1) / 0.32
        if u < 1.5:
            gust(L.t, V, path, u, 0.5, 4.4)
        if k == 0 and u < 1:
            i = min(int(u * (len(Q) - 1)), len(Q) - 1)
            maple(L.t, V, Q[i][0], Q[i][1] - 6, 7.5, 300 * u, alpha=sm(u, 0, 0.15) * (1 - sm(u, 0.8, 1)))
    P.swirl(L.t, V, 186, 94, 11 + 1.2 * wave(t, 2), 1.2, 360 * 2 * t, 3.6, 0.8)


# ---------------------------------------------------------------- 3 working
# Seiza and a bowl of matcha. He lifts it with both hands, sips with his eyes
# shut, and lets out a small happy breath.

def act_working(t):
    T = FRAMES['working'] * 0.05
    up = ease(seg(t, 0.20, 0.36)) * (1 - ease(seg(t, 0.56, 0.70)))
    happy = hold(t, 0.70, 0.74, 0.86, 0.90)
    peek = hold(t, 0.88, 0.91, 0.96, 0.99)
    ex = dict(eyes='happy' if happy > 0.5 else 'soft', look=(0, 14), blush=0.7 + 0.25 * happy,
              mouth='smile', blink=1 - peek if happy < 0.5 else 0)
    ex['ahoge_rot'] = kick(t, 0.72, 8, T) - 3 * up
    rig = dict(chest=1.0 * lilt(t, 1), head=3 + 3 * up + 1.4 * lilt(t, 1, -0.1), hdy=3 * up, br=breath(t))
    return dict(rig=rig, ex=ex, up=up, happy=happy)


def draw_working(L, V, t, a, ph):
    X = V @ M.of(266, GROUND - 436 * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    seiza(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP, -70, 318, -60)
    up = a['up']
    bx, by = 4, lerp(176, 124, up)
    white_arm(f, R, (-104, lerp(262, 240, up)), (bx - 58, by + 18), hand_on=False)
    sleeve(f, R, (100, lerp(262, 240, up)), (bx + 56, by + 22), ph, hang=58, out=(1, 0))
    guard(f, R)
    head_front(f, R.HX, ex)
    P.draw_bowl(f, R.XC, bx, by, 1.05)
    hand(f, R.XC, 'rest', bx - 54, by - 4, -80, 1.0)
    hand(f, R.XC, 'rest', bx + 58, by, 80, 1.0)
    if up < 0.5:
        P.steam(L.t, R.XC, bx, by - 42, 2 * t, 0.8 * (1 - up * 2))
    u = seg(t, 0.72, 0.92)
    if 0 < u < 1:
        mx, my = R.HX.p(10, 118)
        for k in range(3):
            q = (mx + (22 + 10 * k) * u * 4, my - (6 + 8 * k) * u * 4)
            r = (5 + 3 * k) * (0.6 + 0.6 * u)
            L.t.fill(ell(q[0], q[1], r, r * 0.8), P.GRAY, 0.55 * (1 - u))


def seiza(c, X):
    g = poly([(-78, 318, 1), (78, 318, 1), (110, 376), (122, 418), (98, 436), (40, 432), (0, 424), (-40, 432),
              (-98, 436), (-122, 418), (-110, 376)])
    c.ink(X.g(g), B.LW)
    c.grad(X.g(g), [(0, B.HAKAMA), (0.65, B.HAKAMA), (1, B.HAKAMA_LO)], X.p(0, 318), X.p(0, 436))
    c.fill(X.g(poly([(-6, 326, 1), (6, 326, 1), (12, 426, 1), (-12, 426, 1)]).intersection(g)), B.TIGHTS)
    for p0, p1 in (((-6, 330), (-12, 424)), ((6, 330), (12, 424)), ((-50, 334), (-76, 420)), ((50, 334), (76, 420))):
        c.fill(X.g(line([p0, p1], 3.4, smooth=False).intersection(g.buffer(-2))), (43, 29, 31))
    c.fill(X.g(B.maple(-70, 404, 9, 10)), B.LEAF)


# ---------------------------------------------------------------- 4 busy
# Asleep on a sun warmed stone under a maple leaf blanket. He dreams of a
# certain hat, and a little heart floats up in the dream.

def act_busy(t):
    br = breath(t)
    dream = hold(t, 0.50, 0.58, 0.82, 0.92)
    ex = dict(eyes='sleep', blush=0.75 + 0.2 * dream, mouth='smile' if dream > 0.4 else 'tiny')
    ex['ahoge_rot'] = 6 * lilt(t, 1, 0.2)
    rig = dict(br=1.6 * br, head=1.5 * lilt(t, 1, -0.15))
    return dict(rig=rig, ex=ex, br=br, dream=dream)


def draw_busy(L, V, t, a, ph):
    f = L.f
    V = V @ M.of(-4, -22)
    P.draw_stone(L.b, V, 288, 274, w=84, h=22)
    X = V @ M.of(206, 228, -58, 0.29)
    R = Rig(X, **a['rig'])
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_torso(f, R.XC)
    for bx, by in ((356, 256), (346, 266)):
        T = V @ M.of(bx, by, -70, 0.29)
        g = poly([(-18, -40), (18, -40), (19, -4), (26, 1), (28, 12, 1), (-16, 12, 1), (-18, 0)])
        f.part(T.g(g), B.BOOT, B.LW)
        f.fill(T.g(g.intersection(poly([(-30, 5, 1), (40, 5, 1), (40, 14, 1), (-30, 14, 1)]))), B.RED_DK)
    head_front(f, R.HX, ex)
    br = a['br']
    B.draw_maple(f, V @ M.about(304, 252, 1.5 * br, 1 + 0.025 * br), 304, 252, 58, -86, w=2.6)
    f.part(V.g(B.hand('rest', 252, 248 - 1.2 * br, 60, 0.31 / B.HAND)), B.SKIN, 2.4)
    by = 150 + 1.6 * wave(t, 1, 0.1)
    s = 1 + 0.03 * wave(t, 2)
    P.draw_bubble(L.t, V @ M.about(330, by, 0, s), 330, by, 32)
    P.draw_hat(L.t, V, 330 - 2 * a['dream'], by + 8, 0.17, -8 + 7 * lilt(t, 1))
    d = a['dream']
    if d > 0.02:
        P.draw_heart(L.t, V, 352, by - 14 - 6 * d, 8 * back(min(d * 1.2, 1)), 10)
    for k in range(3):
        u = (t + k / 3) % 1
        x = 252 - 24 * u + 4 * math.sin(TAU * u * 1.5 + k)
        y = 168 - 46 * u
        r = (4.5 + 6 * u) * sm(u, 0, 0.15) * (1 - sm(u, 0.75, 1))
        if r > 0.6:
            P.draw_z(L.t, V, x, y, r)


# ---------------------------------------------------------------- 5 precision
# His canon idle, made small: he draws the blade, a falling leaf parts in two
# on a quiet flash, and the sword slides home with a click.

def act_precision(t):
    T = FRAMES['precision'] * 0.05
    out = lerp(6, 118, ease(seg(t, 0.12, 0.30))) if t < 0.66 else lerp(118, 6, ease(seg(t, 0.68, 0.86)))
    focus = hold(t, 0.12, 0.18, 0.62, 0.68)
    done = hold(t, 0.70, 0.74, 0.94, 0.99)
    eyes = 'closed' if done > 0.5 else ('calm' if focus > 0.5 else 'soft')
    look = (-10 * focus, 2 * focus)
    ex = dict(eyes=eyes, look=look, blush=0.4 + 0.2 * done, mouth='smile' if done > 0.5 else 'tiny',
              blink=blink(t, 0.10, w=0.03))
    ex['ahoge_rot'] = kick(t, 0.50, -6, T) + kick(t, 0.87, 5, T)
    rig = dict(hip=2.4, px=-5 + 1.0 * lilt(t, 1), chest=-3.5 + 0.8 * lilt(t, 1), head=3 - 2 * focus + 1.2 * lilt(t, 1, -0.1),
               hdy=-1.5 * bump(t, 0.50, 0.04), br=breath(t))
    return dict(rig=rig, ex=ex, out=out, focus=focus)


def draw_precision(L, V, t, a, ph):
    X = V @ M.of(272, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP, sword=False)
    legs(f, R, dict(at=(-26, SOLE - 12), flip=-1), dict(at=(42, SOLE - 14), flip=-1, rot=-12, knee=3))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_charm(f, R.XP)
    out = a['out']
    rot = -14
    d = (math.cos(math.radians(rot)), math.sin(math.radians(rot)))
    mouth = (52, 240)
    tsuba = (mouth[0] - (out + 6) * d[0], mouth[1] - (out + 6) * d[1])
    grip = (tsuba[0] - 36 * d[0], tsuba[1] - 36 * d[1])
    white_arm(f, R, (-112, 262), (grip[0] + 2, grip[1] - 6), hand_on=False)
    sleeve(f, R, (110, 256), (mouth[0] + 14, mouth[1] - 4), ph, hang=70)
    guard(f, R)
    head_front(f, R.HX, ex)
    shine = seg(t, 0.44, 0.56)
    B.draw_katana(f, R.XC, tsuba[0], tsuba[1], rot, out=out, sheath=120, grip=66, shine=shine if 0 < shine < 1 else 0)
    hand(f, R.XC, 'fist', grip[0], grip[1], 0, 1.0)
    hand(f, R.XC, 'fist', mouth[0] + 14, mouth[1] - 2, 0, 1.0)
    # the leaf, then two halves
    if t < 0.52:
        u = seg(t, 0.14, 0.52)
        x, y, r = falling(u, (150, 26), (168, 118), 1.25, 12, 30)
        maple(L.t, V, x, y, 12, r - 30, alpha=sm(u, 0, 0.12))
    elif t < 0.84:
        u = seg(t, 0.52, 0.84)
        e = 1 - (1 - u) ** 2
        for side in (-1, 1):
            x = 168 + side * 18 * e + 3 * math.sin(TAU * u + side)
            y = 118 + 30 * u * u + side * 5 * e
            half = B.maple(0, 0, 12, -30 + side * 50 * e)
            cut = poly([(-30, 0, 1), (30, -6, 1), (30, 30, 1), (-30, 30, 1)]) if side > 0 else \
                poly([(-30, 0, 1), (30, -6, 1), (30, -30, 1), (-30, -30, 1)])
            g = half.intersection(cut)
            al = 1 - sm(u, 0.6, 1)
            with L.t.fade(al):
                T = V @ M.of(x, y)
                L.t.ink(T.g(g), 1.7)
                L.t.fill(T.g(g), B.LEAF)
    s = seg(t, 0.48, 0.58)
    if 0 < s < 1:
        gust(L.t, V, [(126, 140), (150, 124), (176, 112), (204, 108)], s * 1.45, 0.5, 3.4, 0.95)
    if 0.86 < t < 0.97:
        k = seg(t, 0.86, 0.97)
        tx, ty = R.XC.p(*tsuba)
        Vi = V.inv()
        cx, cy = Vi.p(tx, ty)
        P.draw_sparkle(L.t, V, cx + 2, cy - 10, 7 * back(min(k * 2.2, 1)) * (1 - sm(k, 0.6, 1)) + 0.01)


# ---------------------------------------------------------------- 6 text
# He reads a book of poems. He glances up, finds you looking, and hides behind
# the book with a pink face.

def act_text(t):
    T = FRAMES['text'] * 0.05
    glance = hold(t, 0.30, 0.33, 0.40, 0.42)
    hide = ease(seg(t, 0.40, 0.48)) * (1 - ease(seg(t, 0.74, 0.86)))
    giggle = hold(t, 0.44, 0.50, 0.70, 0.76) * wave(t, 6)
    if glance > 0.5:
        ex = dict(eyes='open', look=(0, -2), sparkle=True, blush=0.75, mouth='o')
    elif hide > 0.3:
        ex = dict(eyes='happy', blush=0.95, lines=True, mouth='smile')
    else:
        ex = dict(eyes='calm', look=(0, 14), blush=0.6, mouth='smile', blink=blink(t, 0.29, 0.93, w=0.028))
    ex['ahoge_rot'] = kick(t, 0.42, 10, T, 2.8) - 5 * hide
    rig = dict(chest=1.0 * lilt(t, 1) + 2 * hide, head=-4 + 5 * hide + 1.0 * giggle + 1.2 * lilt(t, 1, -0.1),
               hdy=1.4 * giggle - 2 * glance, br=breath(t))
    return dict(rig=rig, ex=ex, hide=hide, glance=glance)


def draw_text(L, V, t, a, ph):
    X = V @ M.of(262, GROUND - 430 * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.cross_legged(f, R.XP)
    B.draw_torso(f, R.XC)
    hide = a['hide']
    by = lerp(150, 128, hide) - 4 * a['glance']
    white_arm(f, R, (-118, 252), (-74, by + 22), hand_on=False)
    sleeve(f, R, (116, 252), (78, by + 24), ph, hang=64)
    guard(f, R)
    head_front(f, R.HX, ex)
    P.draw_book(f, R.XC, 0, by, 1.15, -3 + 3 * hide)
    hand(f, R.XC, 'rest', -76, by + 8, -90, 1.0)
    hand(f, R.XC, 'rest', 76, by + 10, 90, 1.0)


# ---------------------------------------------------------------- 7 handwriting
# A haiku on a tanzaku. He ends it with a tiny heart, blushes, blows the ink
# dry, and the wind lifts the words away as little leaves.

def act_handwriting(t):
    T = FRAMES['handwriting'] * 0.05
    ink = ease(seg(t, 0.06, 0.54))
    heart = back(seg(t, 0.56, 0.62)) if t > 0.56 else 0
    shy = hold(t, 0.58, 0.62, 0.80, 0.84)
    blow = hold(t, 0.66, 0.70, 0.78, 0.81)
    fade = 1 - sm(t, 0.86, 0.98)
    writing = hold(t, 0.05, 0.08, 0.52, 0.55)
    stroke = writing * wave(t, 12)
    if blow > 0.5:
        ex = dict(eyes='closed', blush=0.9, mouth='blow')
    elif shy > 0.5:
        ex = dict(eyes='happy', blush=1.0, lines=True, mouth='smile', ahoge='heart')
    else:
        ex = dict(eyes='soft', look=(10, 12 * writing + 4), blush=0.8, mouth='smile', blink=blink(t, 0.03, 0.9, w=0.03))
    ex['ahoge_rot'] = kick(t, 0.58, -8, T) + 2 * stroke
    rig = dict(hip=-2.4, px=5, chest=4 + 0.8 * lilt(t, 1), head=6 + 1.2 * stroke + 2 * shy, hdy=1.0 * stroke, br=breath(t))
    return dict(rig=rig, ex=ex, ink=ink, heart=heart, fade=fade, blow=blow)


def draw_handwriting(L, V, t, a, ph):
    X = V @ M.of(266, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-42, SOLE - 15), flip=1, rot=12, knee=-3), dict(at=(20, SOLE - 12), flip=1))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    tz = M.of(70, 236, 8, 1.05)
    pen = tz.p(*P.tanzaku_pen(a['ink']))
    heart_at = tz.p(-12, 2)
    rest = (0, 262)
    pen = mix(pen, heart_at, ease(seg(t, 0.54, 0.58)))
    pen = mix(pen, rest, ease(seg(t, 0.61, 0.70)) * (1 - ease(seg(t, 0.94, 1.0))))
    rot = 40
    ra = math.radians(rot)
    bx, by = pen[0] + 26 * 1.1 * math.sin(ra), pen[1] - 26 * 1.1 * math.cos(ra)
    hx_, hy_ = M.of(bx, by, rot, 1.1).p(0, -44)
    white_arm(f, R, (-112, 256), (hx_ - 10, hy_ + 18), hand_on=False)
    sleeve(f, R, (112, 262), (98, 318), ph, hang=40)
    guard(f, R)
    head_front(f, R.HX, ex)
    P.draw_tanzaku(f, R.XC, 70, 236, 1.05, 8, ink=a['ink'], alpha=a['fade'], heart_s=a['heart'])
    hand(f, R.XC, 'fist', 96, 318, 0, 1.0)
    P.draw_brush(f, R.XC, bx, by, 1.1, rot)
    hand(f, R.XC, 'fist', hx_, hy_, 0, 1.0)
    if a['blow'] > 0.05:
        mx, my = R.HX.p(14, 112)
        Vi = V.inv()
        cx, cy = Vi.p(mx, my)
        u = seg(t, 0.67, 0.81)
        gust(L.t, V, [(cx + 2, cy), (cx + 12, cy + 4), (cx + 22, cy + 12), (cx + 28, cy + 22)], u * 1.4, 0.6, 2.6, 0.9)
    u = seg(t, 0.86, 1.0)
    if 0 < u < 1:
        Vi = V.inv()
        for k in range(3):
            sx, sy = Vi.p(*R.XC.p(*tz.p(12 - 12 * k, -50 + 20 * k)))
            e = 1 - (1 - u) ** 2
            maple(L.t, V, sx + (28 + 10 * k) * e, sy - (34 - 8 * k) * e, 6.5, 200 * e + 60 * k, alpha=sm(u, 0, 0.15) * (1 - sm(u, 0.6, 1)))


# ---------------------------------------------------------------- 8 unavailable
# A shy, sorry no. Eyes shut, a small shake of the head, the palm up. He
# peeks with one eye to see if you are upset, and shuts it again.

def act_unavailable(t):
    T = FRAMES['unavailable'] * 0.05
    no = hold(t, 0.08, 0.14, 0.38, 0.44)
    shake = no * wave(t, 6)
    peek = hold(t, 0.52, 0.55, 0.70, 0.73)
    ex = dict(eyes=('soft', 'closed') if peek > 0.5 else 'closed', look=(-6, 2), blush=0.85 + 0.15 * peek,
              lines=peek > 0.5, mouth='wavy' if peek < 0.5 else 'tiny')
    ex['ahoge'] = 'droop'
    ex['ahoge_rot'] = -3 * shake
    rig = dict(hip=0.0, px=0.6 * shake, chest=0.8 * shake + 0.8 * lilt(t, 1), head=6 + 4.0 * shake - 2 * peek,
               hdx=2.0 * shake, br=breath(t))
    return dict(rig=rig, ex=ex, shake=shake, peek=peek)


def draw_unavailable(L, V, t, a, ph):
    X = V @ M.of(276, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    # shy feet: both toes turned in
    legs(f, R, dict(at=(-30, SOLE - 12), flip=1, rot=4), dict(at=(30, SOLE - 13), flip=-1, rot=-6, knee=2))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    cheek = R.chest_from_head(138, 98)
    sleeve(f, R, (136, 236), (cheek[0] - 6, cheek[1] + 30), ph, hang=60, out=(1, 0))
    guard(f, R)
    head_front(f, R.HX, ex)
    sy = 26 + 10 * seg(t % 0.5, 0, 0.5)
    sa = 1 - sm((t % 0.5) / 0.5, 0.7, 1)
    faded(L.t, sa, P.draw_sweat, R.HX, -128, sy, 1.25)
    hand(f, R.HX, 'flat', 136, 98, -24, 1.0)
    sh = a['shake']
    white_arm(f, R, (-140, 236), (-172 + 6 * sh, 186), hand_on=False)
    hand(f, R.XC, 'flat', -182 + 6 * sh, 156, -10 + 12 * sh, 1.1)


# ---------------------------------------------------------------- 9 vertical
# Floating with his knees hugged, rising and sinking on a soft updraft.

def act_vertical(t):
    bob = wave(t, 1)
    ex = dict(eyes='closed', blush=0.7, mouth='smile')
    ex['tail'] = -16 - 6 * wave(t, 1, 0.15)
    ex['ahoge_rot'] = 6 * wave(t, 1, 0.3)
    ex['sway'] = -3 * wave(t, 1, 0.2)
    rig = dict(head=-4 + 2 * lilt(t, 1, -0.1), br=breath(t, 2) * 0.8)
    return dict(rig=rig, ex=ex, base=(0, -30 * bob, 2.5 * lilt(t, 1, 0.1)), bob=bob)


def draw_vertical(L, V, t, a, ph):
    bob = a['bob']
    X = V @ M.of(234, 133 - 3.0 * bob, 2.5 * lilt(t, 1, 0.1), 0.235)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    P.swirl(L.b, V @ M.of(234, 133 - 3.0 * bob, 0, 0.235), 0, 400, 150, 1.1, 30 + 360 * t, 18, 0.9)
    head_back(f, R.HX, ex)
    B.draw_torso(f, R.XC)
    sleeve(f, R, (106, 262), (60, 330), ph, hang=70)
    B.hug_knees(f, R.XP)
    white_arm(f, R, (-110, 262), (-40, 340), hand_on=False)
    hand(f, R.XC, 'rest', -40, 344, -80, 1.0)
    hand(f, R.XC, 'rest', 48, 348, 80, 1.0)
    guard(f, R)
    head_front(f, R.HX, ex)
    for k in range(2):
        an = TAU * (t + k / 2)
        x = 234 + 46 * math.cos(an)
        y = 210 - 3 * bob + 10 * math.sin(an)
        maple(L.t if math.sin(an) > 0 else L.b, V, x, y, 8.0 if k else 7.0, 180 * t * 2 + 90 * k)


# ---------------------------------------------------------------- 10 horizontal
# A slow stroll on the spot, humming. Weight rolls from foot to foot.

def act_horizontal(t):
    s = lilt(t, 1)
    st = abs(wave(t, 1))
    ex = dict(eyes='closed', blush=0.6, mouth='cat')
    ex['ahoge_rot'] = 3 * wave(t, 2, 0.15)
    rig = dict(hip=-4.0 * s, px=7 * s, py=-6 * (1 - st), chest=6.0 * s, head=7 - 4.0 * lilt(t, 1, -0.08),
               br=breath(t, 2) * 0.6)
    return dict(rig=rig, ex=ex, s=s)


def draw_horizontal(L, V, t, a, ph):
    X = V @ M.of(236, GROUND - 14 - SOLE * 0.30, 0, 0.30)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    sleeve(f, R, (120, 250), (70, 300), ph, hang=50, width=38)
    ph_ = (t % 1)
    lift_l = max(math.sin(TAU * ph_), 0)
    lift_r = max(-math.sin(TAU * ph_), 0)
    legs(f, R, dict(at=(-34, SOLE - 12 - 30 * lift_l), flip=-1, rot=-18 * lift_l, knee=-6 * lift_l),
         dict(at=(34, SOLE - 12 - 30 * lift_r), flip=1, rot=18 * lift_r, knee=6 * lift_r))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    sw = a['s']
    white_arm(f, R, (-104 - 6 * sw, 258), (-70 - 14 * sw, 300), hand_on=True, hk='rest', hrot=-90, front=False)
    guard(f, R)
    head_front(f, R.HX, ex)
    for k in range(2):
        u = (t + k / 2) % 1
        x = 210 + 60 * u + 8 * math.sin(TAU * u + k)
        y = -110 - 120 * u
        r = (18 + 6 * k) * sm(u, 0, 0.15) * (1 - sm(u, 0.75, 1))
        if r > 1:
            P.draw_note(L.t, X, x, y, r, 12 - 22 * k + 10 * math.sin(TAU * u), pair=k == 1)


# ---------------------------------------------------------------- 11 diagonal1
# Sitting with his back to you, humming. He senses you, glances over his
# shoulder, gets shy, and turns away again with a smile.

def act_diagonal1(t):
    T = FRAMES['diagonal1'] * 0.05
    look = hold(t, 0.28, 0.33, 0.42, 0.46)
    shy = hold(t, 0.42, 0.47, 0.72, 0.80)
    turn = 0.82 + 0.18 * hold(t, 0.26, 0.34, 0.72, 0.84)
    if look > 0.5:
        ex = dict(eyes='open', look=(16, 0), sparkle=True, blush=0.8, mouth='o')
    elif shy > 0.5:
        ex = dict(eyes='happy', blush=1.0, lines=True, mouth='smile')
    else:
        ex = dict(eyes='closed', blush=0.7, mouth='smile')
    ex['turn'] = turn
    ex['ahoge_rot'] = kick(t, 0.44, 9, T, 2.6)
    rig = dict(head=12 - 4 * hold(t, 0.26, 0.34, 0.72, 0.84) + 3 * shy, hdx=6, chest=1.0 * lilt(t, 1),
               hdy=-2 * shy, br=breath(t))
    return dict(rig=rig, ex=ex, shy=shy)


def draw_diagonal1(L, V, t, a, ph):
    X = V @ M.of(236, 290 - 16 - 420 * 0.30, 0, 0.30)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    from shapely import affinity as A
    B.cross_legged(f, R.XP, boots=False)
    B.draw_torso_back(f, R.XC)
    glow = 0.35 + 0.25 * wave(t, 1)
    L.b.fill(R.XC.g(ell(-24, 218, 44, 44)), B.VISION, glow * 0.5)
    B.draw_vision_back(f, R.XC, -24, 218)
    B.draw_sleeve(f, R.XC, (-82, 206), (-104, 262), (-96, 316), hang=70, width=40, out=(-1, 0), swing=ph.get('swing', 0))
    sl = strand([(80, 200), (108, 238)], [54, 50], cap=True)
    f.part(R.XC.g(sl), B.WHITE, B.LW)
    tr = ex['turn']
    H.draw_back(f, R.HX @ M.of(-10, 0))
    H.draw_face(f, R.HX, ex)
    H.draw_front(f, R.HX @ M.of(9, 0), ex)
    sw = ex.get('tail', 0)
    tail = U(strand(H.bend([(-40, 150), (-46, 230), (-30, 290)], (-40, 150), sw), [64, 54, 8], tip=True),
             strand(H.bend([(-26, 160), (-10, 240), (0, 280)], (-26, 160), sw), [40, 32, 6], tip=True))
    f.part(R.XC.g(tail), H.HAIR, B.LW)
    f.fill(R.XC.g(tail.difference(A.translate(tail, -10, 0))), H.HAIR_SH)
    f.part(R.XC.g(strand([(-58, 150), (-16, 146)], [18, 18], cap=True)), hexc('3A2626'), 4)


# ---------------------------------------------------------------- 12 diagonal2
# On a rock, playing a leaf like a flute. He sways with the tune.

def act_diagonal2(t):
    T = FRAMES['diagonal2'] * 0.05
    beat = sum(kick(t, c, 4, T, 2.8, 0.3) for c in (0.0, 0.25, 0.5, 0.75))
    ex = dict(eyes='closed', blush=0.65, mouth='blow')
    ex['ahoge_rot'] = beat
    rig = dict(chest=2.4 * lilt(t, 1), head=-5 - 2.6 * lilt(t, 1, -0.1), br=breath(t, 2) * 0.7)
    return dict(rig=rig, ex=ex)


def draw_diagonal2(L, V, t, a, ph):
    X = V @ M.of(236, 290 - 24 - 500 * 0.29, 0, 0.29)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    P.draw_stone(L.b, X, 0, 430, 170, 70)
    head_back(f, R.HX, ex)
    B.sit_on_rock(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP, -70, 318, -60)
    lf = R.chest_from_head(2, 112)
    white_arm(f, R, (-106, 256), (lf[0] - 36, lf[1] + 24), hand_on=False)
    sleeve(f, R, (106, 260), (lf[0] + 34, lf[1] + 28), ph, hang=70)
    guard(f, R)
    head_front(f, R.HX, ex)
    B.draw_green_leaf(f, R.HX, 2, 112, 30, 90 + 4 * wave(t, 4))
    hand(f, R.XC, 'rest', lf[0] - 32, lf[1] + 20, -70, 1.0)
    hand(f, R.XC, 'rest', lf[0] + 32, lf[1] + 24, 70, 1.0)
    for k in range(3):
        u = (t + k / 3) % 1
        x = 160 + 90 * u + 10 * math.sin(TAU * u * 1.3 + k)
        y = -20 - 130 * u
        r = (20 + 4 * (k % 2)) * sm(u, 0, 0.12) * (1 - sm(u, 0.72, 1))
        if r > 1:
            P.draw_note(L.t, X, x, y, r, 10 - 20 * (k % 2) + 12 * math.sin(TAU * u), pair=k == 1)


# ---------------------------------------------------------------- 13 move
# Cross legged in the air inside a ring of wind. Leaves circle him. Halfway
# round he opens one eye, just to check on you.

def act_move(t):
    T = FRAMES['move'] * 0.05
    bob = wave(t, 1)
    peek = hold(t, 0.55, 0.58, 0.68, 0.71)
    ex = dict(eyes=('soft', 'closed') if peek > 0.5 else 'closed', look=(-4, 0), blush=0.55 + 0.2 * peek,
              mouth='smile')
    ex['tail'] = -12 - 5 * wave(t, 2, 0.2)
    ex['sway'] = -2 * wave(t, 2, 0.25)
    ex['ahoge_rot'] = 5 * wave(t, 2, 0.35)
    rig = dict(head=1.6 * lilt(t, 1, -0.1) + 3 * peek, br=breath(t) * 0.8)
    return dict(rig=rig, ex=ex, base=(0, -24 * bob, 0), bob=bob)


def draw_move(L, V, t, a, ph):
    bob = a['bob']
    X = V @ M.of(234, 124 - 2.4 * bob, 0, 0.25)
    G = V @ M.of(234, 124, 0, 0.25)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    for k in range(6):
        a0 = 360 * (k / 6 + t)
        arc = [(250 * math.cos(math.radians(a0 + j * 9)), 420 + 64 * math.sin(math.radians(a0 + j * 9))) for j in range(6)]
        front = math.sin(math.radians(a0 + 22)) > 0
        c = L.t if front else L.b
        c.fill(G.g(strand(arc, [2, 16, 18, 16, 10, 2])), P.WIND, 0.85)
        c.fill(G.g(strand(arc, [0, 6, 7, 6, 3, 0])), P.WIND_HI, 0.85)
    head_back(f, R.HX, ex)
    B.cross_legged(f, R.XP)
    B.draw_torso(f, R.XC)
    white_arm(f, R, (-140, 256), (-170, 300), hand_on=False, front=False)
    hand(f, R.XC, 'open', -176, 306, -120 + 6 * wave(t, 2), 1.0)
    sleeve(f, R, (136, 252), (170, 298), ph, hang=50)
    hand(f, R.XC, 'open', 176, 304, 120 - 6 * wave(t, 2), 1.0)
    guard(f, R)
    head_front(f, R.HX, ex)
    for k in range(3):
        an = math.radians(360 * (t + k / 3) + 40)
        x = 250 * math.cos(an)
        y = 420 + 64 * math.sin(an)
        B.draw_maple(L.t if math.sin(an) > 0 else L.b, G, x, y, 24, math.degrees(an) * 2)


# ---------------------------------------------------------------- 14 alternate
# He holds a maple leaf up to the sky and turns it in the light. The light
# catches it, and he rises on his toes with a little gasp.

def act_alternate(t):
    T = FRAMES['alternate'] * 0.05
    gasp = hold(t, 0.44, 0.48, 0.60, 0.66)
    toe = hold(t, 0.46, 0.52, 0.62, 0.70)
    ex = dict(eyes='open', look=(-14, -12), sparkle=True, blush=0.6 + 0.3 * gasp,
              mouth='open' if gasp > 0.5 else ('smile' if t > 0.6 else 'o'), blink=blink(t, 0.20, 0.86, w=0.03))
    ex['ahoge_rot'] = kick(t, 0.47, -9, T)
    rig = dict(hip=3.0, px=-6 + 1.0 * lilt(t, 1), py=-10 * toe, chest=-5 + 1.0 * lilt(t, 1),
               head=-6 - 3 * gasp + 1.2 * lilt(t, 1, -0.1), br=breath(t))
    return dict(rig=rig, ex=ex, toe=toe, gasp=gasp)


def draw_alternate(L, V, t, a, ph):
    X = V @ M.of(276, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    toe = a['toe']
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-24, SOLE - 12 - 6 * toe), flip=-1, rot=-14 * toe),
         dict(at=(40, SOLE - 16 - 4 * toe), flip=-1, rot=-14 - 6 * toe, knee=4))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    sleeve(f, R, (104, 258), (40, 236), ph, hang=60)
    hand(f, R.XC, 'flat', 30, 230, -60, 0.95)
    guard(f, R)
    head_front(f, R.HX, ex)
    white_arm(f, R, (-150, 170), (-184, 64), hand_on=False, front=False)
    tw = 16 * math.sin(TAU * t) + 6 * math.sin(TAU * 2 * t + 1)
    B.draw_maple(L.t, R.XC @ M.about(-190, 40, tw), -206, -40, 52, -14)
    hand(f, R.XC, 'fist', -190, 40, 0, 1.0)
    for k, (x, y, r0) in enumerate(((-270, -110, 14), (-140, -120, 10), (-250, 20, 8))):
        sc = max(math.sin(TAU * (t * 2 + k / 3)), 0) ** 2 + 0.8 * a['gasp']
        if sc > 0.05:
            P.draw_sparkle(L.t, R.XC, x, y, r0 * min(sc, 1.2), rot=30 * t)


# ---------------------------------------------------------------- 15 link
# The Wanderer pops in at the corner. Kazuha lights up: wide eyes, hands on
# his cheeks, and his ahoge turns into a heart. The Wanderer looks away,
# a little pink, and slips out again.

def act_link(t):
    T = FRAMES['link'] * 0.05
    there = back(seg(t, 0.06, 0.16)) * (1 - ease(seg(t, 0.82, 0.92)))
    love = hold(t, 0.16, 0.20, 0.86, 0.94)
    hands = ease(seg(t, 0.17, 0.27)) * (1 - ease(seg(t, 0.86, 0.96)))
    if love > 0.5:
        ex = dict(eyes='wide', look=(12, 0), sparkle=True, blush=0.95, lines=True, mouth='open',
                  ahoge='heart', ahoge_s=0.6 + 0.4 * back(seg(t, 0.17, 0.25)))
    else:
        ex = dict(eyes='soft', look=(6 * there, 0), blush=0.6, mouth='smile', blink=blink(t, 0.04, 0.97, w=0.03))
    ex['ahoge_rot'] = kick(t, 0.18, 8, T, 2.6) + 3 * love * wave(t, 3)
    rig = dict(hip=-2.0, px=4, chest=3 + 1.0 * lilt(t, 1), head=7 * love + 2 * (1 - love) + 1.6 * love * wave(t, 3, 0.1),
               hdy=-4 * bump(t, 0.19, 0.04), br=breath(t, 2) * (0.6 + 0.6 * love))
    return dict(rig=rig, ex=ex, there=there, love=love, hands=hands)


def draw_link(L, V, t, a, ph):
    X = V @ M.of(252, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    th = a['there']
    if th > 0.02:
        side = hold(t, 0.48, 0.54, 0.74, 0.80)
        T = V @ M.about(334, 218, 0, max(th, 0.02))
        P.draw_wanderer_peek(L.b, T, 334, 218, 0.24, -16 - 8 * side,
                             look=(-10 + 20 * side, 0), lid=-2 + 8 * side + 26 * blink(t, 0.40, w=0.03),
                             blush=0.6 + 0.4 * side)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-30, SOLE - 12), flip=1, rot=6), dict(at=(30, SOLE - 13), flip=-1, rot=-4))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    k = a['hands']
    cl = R.chest_from_head(-128, 100)
    cr = R.chest_from_head(128, 100)
    dl, dr = (-96, 300), (96, 300)
    hl = mix(dl, cl, k)
    hr = mix(dr, cr, k)
    sleeve(f, R, mix((96, 250), (120, 240), k), (hr[0] - 10 * k, hr[1] + 30 * k), ph, hang=lerp(86, 60, k), out=(1, 0))
    white_arm(f, R, mix((-104, 256), (-120, 240), k), (hl[0] + 10 * k, hl[1] + 30 * k), hand_on=False)
    guard(f, R)
    head_front(f, R.HX, ex)
    hand(f, R.XC, 'flat' if k > 0.5 else 'rest', hl[0], hl[1], lerp(-90, 20, k), 1.0)
    hand(f, R.XC, 'flat' if k > 0.5 else 'rest', hr[0], hr[1], lerp(90, -20, k), 1.0)
    for j in range(3):
        u = seg(t, 0.20 + 0.12 * j, 0.56 + 0.12 * j)
        if 0 < u < 1:
            x = 230 + 30 * j + 14 * math.sin(TAU * u + j)
            y = -110 - 150 * u + 30 * j
            P.draw_heart(L.t, X, x, y, (24 - 5 * j) * back(seg(u, 0, 0.2)) * (1 - sm(u, 0.75, 1)) + 0.1, 14 - 12 * j)


# ---------------------------------------------------------------- 16 extra
# He wears the Wanderer's big hat and giggles. It slides down over his eyes,
# he pushes it back up, peeks at you, and giggles again.

def act_extra(t):
    T = FRAMES['extra'] * 0.05
    slip = ease(seg(t, 0.30, 0.40)) * (1 - ease(seg(t, 0.46, 0.58)))
    peek = hold(t, 0.58, 0.61, 0.66, 0.70)
    gig = (hold(t, -0.1, 0.02, 0.24, 0.30) + hold(t, 0.68, 0.74, 0.98, 1.1)) * wave(t, 8)
    if peek > 0.5:
        ex = dict(eyes='open', look=(0, -4), sparkle=True, blush=0.95, lines=True, mouth='o')
    elif slip > 0.3:
        ex = dict(eyes='closed', blush=0.9, mouth='o' if slip > 0.6 else 'wavy')
    else:
        ex = dict(eyes='happy', blush=0.95, lines=True, mouth='open')
    ex['ahoge_rot'] = kick(t, 0.58, 6, T)
    rig = dict(hip=-2, px=4, chest=3 + 1.0 * lilt(t, 1), head=-4 + 2 * gig + 3 * slip, hdy=1.6 * abs(gig),
               br=breath(t, 2) * 0.7)
    return dict(rig=rig, ex=ex, slip=slip, push=hold(t, 0.42, 0.46, 0.56, 0.62))


def draw_extra(L, V, t, a, ph):
    X = V @ M.of(262, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    head_back(f, R.HX, ex)
    B.draw_back_bits(f, R.XP)
    legs(f, R, dict(at=(-42, SOLE - 15), flip=1, rot=12, knee=-3), dict(at=(20, SOLE - 12), flip=1))
    B.draw_hakama(f, R.XP)
    B.draw_torso(f, R.XC)
    B.draw_hilt(f, R.XP)
    B.draw_charm(f, R.XP)
    slip = a['slip']
    hy = 70 * slip
    hl = R.chest_from_head(-186, 4 + hy)
    hr = R.chest_from_head(186, -18 + hy)
    sleeve(f, R, (128, 210), (hr[0] - 36, hr[1] + 30), ph, hang=50, out=(1, 0))
    white_arm(f, R, (-128, 210), (hl[0] + 36, hl[1] + 30), hand_on=False)
    guard(f, R)
    head_front(f, R.HX, ex)
    P.draw_hat(f, R.HX, 4, hy, 1.38, -7 - 7 * slip, veil=False, under=True)
    hand(f, R.HX, 'fist', -186, 4 + hy, 0, 1.0)
    hand(f, R.HX, 'fist', 186, -18 + hy, 0, 1.0)
    for j in range(2):
        u = (t * 1 + j / 2) % 1
        on = 1 - hold(t, 0.30, 0.34, 0.60, 0.66)
        x = 236 + 30 * j + 10 * math.sin(TAU * u + j)
        y = -80 + 60 * j - 120 * u
        r = (22 - 8 * j) * sm(u, 0, 0.15) * (1 - sm(u, 0.75, 1)) * on
        if r > 1:
            P.draw_heart(L.t, X, x, y, r, 14 - 24 * j)


# ---------------------------------------------------------------- springs

ACTS = {n: globals()['act_' + n] for n in FRAMES}
DRAWS = {n: globals()['draw_' + n] for n in FRAMES}
_SPR = {}


def _resp(drive, T, hz, zeta):
    """Periodic steady state of a damped spring pushed by drive (one loop)."""
    n = len(drive)
    f = np.fft.rfftfreq(n, T / n)
    w, w0 = TAU * f, TAU * hz
    return np.fft.irfft(np.fft.rfft(drive) / (w0 * w0 - w * w + 2j * zeta * w0 * w), n)


def _acc(x, T):
    n = len(x)
    f = np.fft.rfftfreq(n, T / n)
    return np.fft.irfft(np.fft.rfft(x) * -(TAU * f) ** 2, n)


def springs(name):
    if name in _SPR:
        return _SPR[name]
    n = 240
    T = FRAMES[name] * 0.05
    hx, hy, th, cx = [], [], [], []
    for i in range(n):
        a = ACTS[name](i / n)
        b = a.get('base', (0, 0, 0))
        R = Rig(M.of(b[0], b[1], b[2]), **a['rig'])
        x, y = R.HX.p(0, -40)
        hx.append(x)
        hy.append(y)
        th.append(math.degrees(math.atan2(R.HX.m[1, 0], R.HX.m[0, 0])))
        cx.append(R.XC.p(96, 290)[0])
    hx, hy, th, cx = (np.array(v) for v in (hx, hy, th, cx))
    ax, ay, aa, ac = _acc(hx, T), _acc(hy, T), _acc(th, T), _acc(cx, T)
    w_t = TAU * 1.4
    tail = 2.6 * 57.3 / 150 * _resp(ax, T, 1.4, 0.45) - _resp(aa + w_t * w_t * 0.35 * th, T, 1.4, 0.45)
    w_s = TAU * 1.9
    sway = 1.6 * 57.3 / 150 * _resp(ax, T, 1.9, 0.5) - 0.6 * _resp(aa + w_s * w_s * 0.25 * th, T, 1.9, 0.5)
    ahoge = -2.2 * 57.3 / 70 * _resp(ax, T, 2.4, 0.32) - 0.9 * _resp(aa, T, 2.4, 0.32) - 1.6 * 57.3 / 70 * _resp(ay, T, 2.4, 0.32)
    swing = -2.4 * _resp(ac, T, 1.5, 0.4) / 86

    def soft(v, lim):
        return lim * np.tanh(v / lim)

    _SPR[name] = dict(tail=soft(tail, 22), sway=soft(sway, 8), ahoge_rot=soft(ahoge, 16), swing=soft(swing, 0.35))
    return _SPR[name]


def phys(name, t):
    s = springs(name)
    n = len(s['tail'])
    u = (t % 1) * n
    i = int(u)
    k = u - i
    return {key: float(v[i % n] * (1 - k) + v[(i + 1) % n] * k) for key, v in s.items()}


# ---------------------------------------------------------------- entry

class Layers:
    def __init__(self, w, h, ss=2):
        self.b = Canvas(w, h, ss)
        self.f = Canvas(w, h, ss)
        self.t = Canvas(w, h, ss)


def render(name, L, V, t, outline=2.6):
    """Paint pose `name` at time t into layers L through V."""
    a = ACTS[name](t % 1)
    DRAWS[name](L, V, t % 1, a, phys(name, t))
    if outline:
        L.f.outline(outline)
    return a
