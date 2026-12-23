"""Draw the two moving pictures in the README: the title and the size chart.

    python src/media.py path/to/DelaGothicOne-Regular.ttf

The typeface is Dela Gothic One, from Google Fonts.
"""

import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import body
from engine import C, M, R, bump, finish, over
from states import Scene
from vec import Canvas
from vec import M as Mat

ROOT = Path(__file__).resolve().parent.parent
FRAMES = 60
INK, DUSK, PEACH, CORAL = (43, 29, 31), (250, 222, 208), (255, 236, 226), (241, 124, 103)

# ---------- title ----------
W, H, GROUND = 1440, 470, 408
CAP, LEFT, OUTLINE = 158, 92, 8
# pose, letter it stands on, shift from that letter's centre, scale
CAST = [
    ("diagonal2", 0, 0, 0.80),
    ("working", 1, 0, 0.80),
    ("link", 2, -10, 0.80),
    ("text", 3, 0, 0.80),
    ("normal", 4, -6, 0.80),
    ("extra", 5, 0, 0.80),
]
# Maple leaves on the wind: height, size, start, which way they spin
DRIFT = [(70, 1.5, 0.05, 1), (150, 1.2, 0.30, -1), (60, 1.0, 0.55, 1), (200, 1.35, 0.78, -1)]


def actor(job):
    """One pose without its pointer symbol, as premultiplied frames cropped to C x C."""
    pose, scale = job
    cv2.setNumThreads(1)
    scene = Scene(pose)
    setattr(scene, "s_" + pose, lambda *a, **k: None)  # no pointer symbol in the title
    size, out = round(C * scale), []
    low, mid = 0, []
    for i in range(FRAMES):
        back, figure, front = scene.frame(i / FRAMES)
        ys, xs = np.nonzero(np.maximum(back[..., 3], figure[..., 3]) > 0.5)
        low = max(low, ys.max())
        ys, xs = np.nonzero(figure[..., 3] > 0.5)
        mid.append(xs[ys > ys.max() - 40 * M].mean())
        flat = over(over(back, figure), front)
        out.append(cv2.resize(flat, (size, size), interpolation=cv2.INTER_AREA))
    # where his feet are, so he can stand on a letter
    feet = (low / M, float(np.median(mid)) / M)
    return pose, (out, feet)


def lay(canvas, picture, x, y):
    h, w = picture.shape[:2]
    x, y = round(x), round(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    part = picture[y0 - y : y1 - y, x0 - x : x1 - x]
    view = canvas[y0:y1, x0:x1]
    view *= 1 - part[..., 3:]
    view += part[..., :3]


def premultiplied(image):
    a = np.asarray(image.convert("RGBA")).astype(np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:]
    return a


def letters(font_path):
    """Every letter as its own picture, so each one can give a little under his feet."""
    k = 3
    font = ImageFont.truetype(font_path, 1000)
    box = font.getbbox("E")
    font = ImageFont.truetype(font_path, round(1000 * CAP * k / (box[3] - box[1])))
    stroke, pad, x, out = OUTLINE * k, 14 * k, LEFT, []
    for ch in "KAZUHA":
        b = font.getbbox(ch)
        w, h = b[2] - b[0], b[3] - b[1]
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
        d = ImageDraw.Draw(im)
        d.text((pad - b[0], pad - b[1]), ch, font=font, fill="white", stroke_width=stroke, stroke_fill=INK)
        out.append((im, x, w / k, pad / k))
        x += w / k
    spare = W - LEFT - x
    step = spare / (len(out) - 1)
    return [(im, x + i * step, w, p) for i, (im, x, w, p) in enumerate(out)], k


def leaf(size, rot):
    c = Canvas(160, 160, 1)
    body.draw_maple(c, Mat.of(0, 0, 0, 1), 80, 80, 13 * size * 2.6, rot, w=2.8)
    return premultiplied(c.out().resize((80, 80), Image.LANCZOS))


def drift(canvas, t):
    """Maple leaves on the wind, behind the letters."""
    for i, (y, size, start, spin) in enumerate(DRIFT):
        u = (t + start) % 1
        sway = math.sin(2 * math.pi * (2 * u + 0.3 * i))
        piece = leaf(size, spin * 360 * u + 30 * sway)
        lay(canvas, piece, W + 40 - u * (W + 120), y + 18 * sway - 40)


def title(font_path, cast):
    glyphs, k = letters(font_path)
    small = ImageFont.truetype(font_path, 26)
    frames = []
    for i in range(FRAMES):
        t = i / FRAMES
        canvas = np.empty((H, W, 3), np.float32)
        top, bottom = np.array(DUSK, np.float32) / 255, np.array(PEACH, np.float32) / 255
        g = np.linspace(0, 1, GROUND)[:, None, None]
        canvas[:GROUND] = top * (1 - g) + bottom * g
        drift(canvas, t)
        canvas[GROUND:] = np.array(INK, np.float32) / 255
        tops = []
        for n, (im, x, w, pad) in enumerate(glyphs):
            # the letter under the reader breathes with him, the one under the tea gives on each sip
            give = 0.0
            if n == 1:
                give = 0.02 * bump(t, 0.25, 0.08)
            if n == 4:
                give = 0.02 * bump(t, 0.62, 0.06)
            width = round(im.width / k * (1 + give * 0.5))
            height = round(im.height / k * (1 - give))
            flat = cv2.resize(premultiplied(im), (width, height), interpolation=cv2.INTER_AREA)
            y = GROUND - OUTLINE + 1 - (height - pad)
            lay(canvas, flat, x + w / 2 - width / 2, y)
            tops.append(y + pad - OUTLINE)
        for pose, n, dx, scale in CAST:
            frames_, (feet, middle) = cast[pose]
            x = glyphs[n][1] + glyphs[n][2] / 2 + dx
            lay(canvas, frames_[i], x - middle * scale, tops[n] - feet * scale + 3)
        im = Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8))
        d = ImageDraw.Draw(im)
        y = (GROUND + H) / 2 + 1
        d.text((LEFT - 8, y), "cursors", font=small, fill="white", anchor="lm")
        d.text((W - LEFT + 8, y), "Windows  Linux  macOS", font=small, fill=CORAL, anchor="rm")
        frames.append(im)
    return frames


# ---------- size chart ----------
def sizes(font_path):
    label = ImageFont.truetype(font_path, 19)
    scales = {32: 1.35, 48: 1.12, 64: 1.12, 96: 1.0}
    scene, frames = Scene("normal"), []
    cw, ch = 760, 170
    for i in range(FRAMES):
        im = Image.new("RGB", (cw, ch), "white")
        d = ImageDraw.Draw(im)
        d.rectangle((cw // 2, 0, cw, ch), fill=(30, 24, 26))
        x = 28
        for size, scale in scales.items():
            pointer = Image.fromarray(finish(*scene.frame(i / FRAMES, scale), size))
            for half, ink in ((0, (92, 64, 60)), (cw // 2, (236, 200, 190))):
                im.paste(pointer, (x + half, 118 - size), pointer)
                d.text((x + half + size / 2, 143), str(size), font=label, fill=ink, anchor="mm")
            x += size + 28
        frames.append(im)
    return frames


def save(name, frames, quality):
    path = ROOT / "media" / name
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50, loop=0, quality=quality, method=4)
    print(name, frames[0].size, f"{path.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        chart = pool.submit(sizes, sys.argv[1])
        cast = dict(pool.map(actor, [(p, s) for p, _, _, s in CAST]))
        save("title.webp", title(sys.argv[1], cast), 84)
        save("sizes.webp", chart.result(), 88)
