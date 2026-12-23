"""Shared pieces for the cursor frames: easing, float layers, wind ribbons, the
pointer symbols, and the last step that shrinks a frame to a cursor size.

Coordinates are in pixels of the original 468x311 cell. The master canvas is
C x C, painted at M times that size and scaled down per cursor size. Layers are
premultiplied float RGBA.
"""

import math
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as nd

ART = Path(__file__).resolve().parent.parent / "art"
M = 4
C = 288
R = C * M
TAU = 2 * math.pi
CORAL = (0.945, 0.486, 0.404)  # sango-shu, the coral red of maple leaves in the sun
PEACH = (1.0, 0.78, 0.66)
EMBER = (0.55, 0.16, 0.11)
MINT = (0.50, 0.95, 0.82)  # his wind
PINE = (0.03, 0.42, 0.40)
INK = (0.17, 0.11, 0.12)
WHITE = (1, 1, 1)


# ---------- easing ----------
def sm(x, a=0.0, b=1.0):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def wrap(d):
    return (d + 0.5) % 1 - 0.5


def bump(t, c, w):
    d = abs(wrap(t - c)) / w
    return 0.0 if d >= 1 else (math.cos(math.pi * d) + 1) / 2


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def wave(t, k=1, o=0.0):
    return math.sin(TAU * (k * t + o))


def hold(t, a, b, c, d):
    return float(sm(t, a, b) * (1 - sm(t, c, d)))


# ---------- layers ----------
def new():
    return np.zeros((R, R, 4), np.float32)


def over(dst, src):
    if isinstance(src, tuple):  # flat colour through a uint8 mask, only inside its bbox
        m, col, a = src
        x, y, w, h = cv2.boundingRect(m)
        if w == 0:
            return dst
        k = (m[y : y + h, x : x + w].astype(np.float32) * (a / 255))[..., None]
        d = dst[y : y + h, x : x + w]
        d *= 1 - k
        d += k * np.array((*col, 1.0), np.float32)
        return dst
    dst *= 1 - src[..., 3:]
    dst += src
    return dst


def solid(mask, col, a=1.0):
    return (mask, col, float(a))


def pt(P):
    return np.round(np.asarray(P, np.float32) * M * 16).astype(np.int32)


def poly_mask(polys):
    m = np.zeros((R, R), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [pt(p).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
    return m


def ribbon_poly(P, W):
    P = np.asarray(P, float)
    W = np.asarray(W, float)
    d = np.gradient(P, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    return np.r_[P + n * W[:, None] / 2, (P - n * W[:, None] / 2)[::-1]]


def ribbon(L, P, W, a=1.0, core=MINT, edge=PINE, ew=1.6, hi=True):
    """Tapered wind stroke: dark edge so it reads on white, bright core so it reads on black."""
    if a <= 0.01 or len(P) < 3:
        return L
    W = np.asarray(W, float)
    over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W + 2 * ew * np.clip(W / 3, 0, 1), 0.05))]), edge, a))
    over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W, 0.05))]), core, a))
    if hi:
        over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W * 0.38, 0.03))]), WHITE, a * 0.85))
    return L


def load(path):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    return np.dstack([im[..., 2], im[..., 1], im[..., 0], im[..., 3]])


# ---------- symbols ----------
class Sym:
    """The pointer symbol of one pose, cut into its separate parts so each can move."""

    def __init__(self, name, org):
        im = load(ART / f"{name}_sym.png")
        self.org = org
        self.shift = (0.0, 0.0)
        lab, k = nd.label(im[..., 3] > 0.4, np.ones((3, 3)))
        self.parts = []
        for i, o in enumerate(nd.find_objects(lab), 1):
            if (lab[o] == i).sum() < 800:
                continue
            y0, y1, x0, x1 = max(o[0].start - 10, 0), o[0].stop + 10, max(o[1].start - 10, 0), o[1].stop + 10
            c = im[y0:y1, x0:x1].copy()
            c[..., 3] *= nd.binary_dilation(lab[y0:y1, x0:x1] == i, iterations=5)
            # the coral fill, as opposed to the dark outline
            f = np.clip((c[..., 0] - 0.45) / 0.2, 0, 1) * c[..., 3]
            self.parts.append(
                dict(
                    im=c,
                    fill=cv2.GaussianBlur(f, (0, 0), 0.8),
                    x0=x0 / 4,
                    y0=y0 / 4,
                    cx=(o[1].start + o[1].stop) / 8,
                    cy=(o[0].start + o[0].stop) / 8,
                )
            )

    def draw(self, L, i=0, piv=None, rot=0.0, sx=1.0, sy=None, dx=0.0, dy=0.0, tcol=None, ta=0.0, shine=None,
             alpha=1.0, opt=1.0, free=False):
        if not free:
            dx += self.shift[0]
            dy += self.shift[1]
        q = self.parts[i]
        sy = sx if sy is None else sy
        px, py = piv or (q["cx"], q["cy"])
        sx *= opt
        sy *= opt
        im = q["im"].copy()
        f = q["fill"][..., None]
        if ta > 0:
            im[..., :3] = im[..., :3] * (1 - f * ta) + np.array(tcol, np.float32) * f * ta
        if shine is not None and 0 < shine < 1:
            h, w = im.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w]
            d = (xx + yy * 0.55) / (w + h * 0.55)
            b = np.exp(-(((d - (shine * 1.5 - 0.25)) / 0.085) ** 2))[..., None] * f * 0.95
            im[..., :3] = im[..., :3] * (1 - b) + b
        im[..., :3] *= im[..., 3:]
        a = math.radians(rot)
        c, k = math.cos(a), math.sin(a)
        A = np.array([[c * sx, -k * sy], [k * sx, c * sy]])
        o = np.array([q["x0"] - px, q["y0"] - py])
        t = (A @ o + np.array([px + dx - self.org[0], py + dy - self.org[1]])) * M
        h, w = im.shape[:2]
        co = (A * M / 4) @ np.array([[0, w, 0, w], [0, 0, h, h]], float) + t[:, None]
        x0, y0 = np.maximum(np.floor(co.min(1)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(co.max(1)).astype(int) + 2, R)
        if x1 <= x0 or y1 <= y0:
            return L
        A2 = np.c_[A * M / 4, t - np.array([x0, y0])].astype(np.float32)
        big = cv2.warpAffine(im, A2, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT) * alpha
        d = L[y0:y1, x0:x1]
        d *= 1 - big[..., 3:]
        d += big
        return L


# ---------- output ----------
def finish(back, fig, front, size, rim=1.0):
    """fig gets a hairline white rim: invisible on white, keeps the dark ink readable on dark UIs"""
    k = 4
    S = size * k
    a = cv2.resize(fig[..., 3], (S, S), interpolation=cv2.INTER_AREA)
    r = max(int(round(rim * k)), 1)
    d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    d = cv2.GaussianBlur(d, (0, 0), 0.8)

    def ds(L):
        return cv2.resize(L, (size, size), interpolation=cv2.INTER_AREA)

    B, Fg, Fr = ds(back), ds(fig), ds(front)
    d = cv2.resize(d, (size, size), interpolation=cv2.INTER_AREA) * 0.94
    o = B
    o *= 1 - d[..., None]
    o += d[..., None]
    o *= 1 - Fg[..., 3:]
    o += Fg
    o *= 1 - Fr[..., 3:]
    o += Fr
    if size <= 96:
        amt = {32: 0.55, 40: 0.5, 48: 0.45, 64: 0.38, 80: 0.3, 96: 0.22}.get(size, 0.2)
        bl = cv2.GaussianBlur(o, (0, 0), 0.8)
        o[..., :3] += amt * (o[..., :3] - bl[..., :3]) * (o[..., 3:] > 0.5)
    A = np.clip(o[..., 3:], 0, 1)
    rgb = np.where(A > 1 / 255, o[..., :3] / np.maximum(A, 1 / 255), 0)
    return (np.dstack([np.clip(rgb, 0, 1), A]) * 255 + 0.5).astype(np.uint8)
