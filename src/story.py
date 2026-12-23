"""Draw the ten second story in the README, where Scara answers his message.

    python src/story.py path/to/DelaGothicOne-Regular.ttf

The typeface is Dela Gothic One, from Google Fonts.
"""

import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

import body
import props
from engine import C, finish
from states import FRAMES, Scene
from vec import Canvas
from vec import M as Mat

ROOT = Path(__file__).resolve().parent.parent
W, H, BAR, K = 960, 520, 48, 2
POINTER = 160
INK, BLUSH, SKY = (43, 29, 31), (252, 226, 214), (246, 206, 190)
CORAL, PAPER, SOFT = (241, 124, 103), (255, 246, 241), (150, 110, 102)
# In Japan "the moon is lovely" is a famous way to say I love you without saying it.
# Scara has lived there long enough to know exactly what it means.
MESSAGE = "The moon is lovely tonight..."

# The window, relative to its top left corner.
WIN = (560, 334)
FIELD = (32, 118, 496, 70)
SEND, REPLY = (32, 234, 150, 58), (206, 206, 322, 112)
HOME = (120, 40)

# pose, first frame, where the pointer is by the end of it, frames it needs to get there,
# and how far into its own loop the pose starts
SHOTS = [
    ("normal", 0, (430, 200), 26, 0),
    ("text", 26, (430, 200), 1, 0),
    ("normal", 74, (276, 312), 12, 20),
    ("link", 86, (276, 312), 1, 0),
    ("busy", 102, (276, 312), 1, 22),
    ("normal", 142, (636, 318), 13, 0),
    ("alternate", 155, (636, 318), 1, 4),
    ("normal", 209, (742, 290), 15, 0),
]
START, END = (742, 290), 236
CLICK, SENT, GUST = 95, 142, 186
OPENING = 22  # the file starts here, so a paused picture shows an open window


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def pop(t):
    """Grow from nothing, go a little too far, settle."""
    if t <= 0:
        return 0
    return 1 - math.exp(-6 * t) * math.cos(9 * t) if t < 1 else 1


def acting(pose):
    cv2.setNumThreads(1)
    scene, out = Scene(pose), []
    for i in range(FRAMES[pose]):
        layers = scene.frame(i / FRAMES[pose], 1.12)
        spot = (scene.hot[0] * POINTER / C, scene.hot[1] * POINTER / C)
        out.append((Image.fromarray(finish(*layers, POINTER)), spot))
    return pose, out


def small(paint, size, room=400):
    """One of the props on its own, drawn big and shrunk to size."""
    c = Canvas(room, room, 1)
    paint(c)
    return c.out().resize((size, size), Image.LANCZOS)


def visitor(i):
    """Scara in the reply, blinking and looking up at Kazuha's pointer."""
    turn = 2 * math.pi * i / 24
    shut = 1.0 if 9 < i < 13 else 0.0
    return small(
        lambda c: props.draw_wanderer_peek(
            c, Mat.of(0, 0, 0, 1), 260, 290, 1.25, 4 * math.sin(turn), look=(8, -4), lid=-2 + 30 * shut, blush=0.9
        ),
        138 * K,
        520,
    )


def pointer_at(f):
    """Which pose is on, how long it has been on, and where the pointer is."""
    here, now = START, None
    for pose, first, to, need, skip in SHOTS:
        if f < first:
            break
        t = ease((f - first) / need)
        bend = math.sin(math.pi * t) * 0.08
        x = here[0] + (to[0] - here[0]) * t + (to[1] - here[1]) * bend
        y = here[1] + (to[1] - here[1]) * t - (to[0] - here[0]) * bend
        now, here = (pose, f - first + skip, (x, y)), to
    return now


class Pen:
    def __init__(self, size, font_path):
        self.image = Image.new("RGBA", (size[0] * K, size[1] * K))
        self.draw = ImageDraw.Draw(self.image)
        self.font_path = font_path

    def box(self, x, y, w, h, fill, r=14, line=4, ink=INK):
        self.draw.rounded_rectangle([v * K for v in (x, y, x + w, y + h)], r * K, fill, ink, line * K)

    def text(self, x, y, words, size, fill=INK, anchor="lm"):
        font = ImageFont.truetype(self.font_path, size * K)
        self.draw.text((x * K, y * K), words, font=font, fill=fill, anchor=anchor)
        return font.getlength(words) / K


def window(f, font_path, guest):
    pen = Pen((WIN[0] + 8, WIN[1] + 8), font_path)
    pen.box(4, 4, *WIN, "white", r=20, line=5)
    pen.box(4, 4, WIN[0], 56, BLUSH, r=20, line=5)
    pen.draw.rectangle([v * K for v in (9, 36, WIN[0] - 1, 56)], BLUSH)
    pen.draw.rectangle([v * K for v in (6, 55, WIN[0] + 2, 60)], INK)
    pen.text(32, 32, "New message", 21)
    pen.text(32, 90, "To", 17, SOFT)
    pen.text(66, 90, "Scara", 17)

    x, y, w, h = FIELD
    writing = 26 <= f < 74
    pen.box(x, y, w, h, "white" if writing else PAPER)
    typed = MESSAGE[: max(0, (f - 28) * len(MESSAGE) // 44)]
    end = x + 22 + pen.text(x + 22, y + h / 2, typed, 25)
    if writing and (f // 7) % 2 == 0:
        pen.draw.rectangle([v * K for v in (end + 4, y + 18, end + 8, y + h - 18)], INK)

    x, y, w, h = SEND
    pressed = 5 if CLICK <= f < CLICK + 4 else 0
    busy, sent = CLICK + 4 <= f < SENT, f >= SENT
    pen.box(x, y + 6, w, h, INK, line=1)
    pen.box(x, y + pressed, w, h, PAPER if busy or sent else CORAL)
    if busy:
        share = ease((f - CLICK - 4) / (SENT - CLICK - 8))
        if share * (w - 20) > 14:
            pen.box(x + 10, y + 21, share * (w - 20), h - 42, CORAL, r=7, line=1, ink=CORAL)
    else:
        pen.text(x + w / 2, y + h / 2 + pressed, "Sent" if sent else "Send", 21, "white" if not sent else INK, anchor="mm")

    grow = pop((f - SENT - 3) / 14)
    if grow > 0.2:
        x, y, w, h = REPLY
        cx, cy = x + w / 2, y + h / 2
        pen.box(cx - w * grow / 2, cy - h * grow / 2, w * grow, h * grow, PAPER, r=18)
        if grow > 0.7:
            pen.text(x + 118, y + 38, "Scara", 17, SOFT)
            pen.text(x + 118, y + 74, "...it is.", 27)
            side = round(guest.width * grow)
            face = guest.resize((side, side), Image.LANCZOS)
            spot = (round((x + 60) * K - side / 2), round((y + h - 4) * K - side * 0.86))
            pen.image.alpha_composite(face, spot)
    return pen.image


def gust(late):
    """What his happy little gust sends across the desk: maple leaves, and a heart or two."""
    out = []
    for i in range(9):
        u = (late - 0.6 * i) / 20
        if 0 < u < 1:
            x = 530 - (590 + 40 * (i % 4)) * (1 - (1 - u) ** 1.7)
            y = 330 + (i - 4) * 46 * u + 22 * math.sin(5 * u + 1.7 * i)
            out.append((i % 4 == 3, x, y, (4 * u + i) * 40, 1 - ease((u - 0.75) / 0.25)))
    return out


def frame(job):
    f, font_path, sprites, guest, bits = job
    stage = Image.new("RGBA", (W * K, H * K), SKY)
    grow = pop((f - 2) / 16)
    late = max(0, f - GUST)
    x = HOME[0] - 10 * late - 3.4 * late**2
    y = HOME[1] + 9 * math.sin(late * 0.7) + 2.2 * late
    turn = 1.6 * late + 4 * math.sin(late * 0.55)
    if grow > 0.03 and x + WIN[0] > -120:
        page = window(f, font_path, guest)
        size = (round(page.width * grow), round(page.height * (2 * grow - grow * grow)))
        page = page.resize(size, Image.LANCZOS) if grow != 1 else page
        cx, cy = (x + WIN[0] / 2) * K, (y + WIN[1] / 2) * K
        page = page.rotate(turn, Image.BICUBIC, expand=True) if late else page
        layer = Image.new("RGBA", stage.size)
        layer.paste(page, (round(cx - page.width / 2), round(cy - page.height / 2)))
        stage = Image.alpha_composite(stage, layer)
    for love, bx, by, angle, size in gust(late):
        side = round(74 * K * size)
        if side > 8:
            bit = bits[love].rotate(angle if not love else 0.15 * angle, Image.BICUBIC)
            layer = Image.new("RGBA", stage.size)
            bit = bit.resize((side, side), Image.LANCZOS)
            layer.paste(bit, (round(bx * K - side / 2), round(by * K - side / 2)))
            stage = Image.alpha_composite(stage, layer)

    pen = Pen((W, BAR), font_path)
    pen.draw.rectangle([0, 0, W * K, BAR * K], INK)
    pose, age, spot = pointer_at(f)
    at = 40
    for name in ("Normal", "Text", "Link", "Busy", "Alternate"):
        on = name.lower() == pose
        at += pen.text(at, BAR / 2, name, 18, "white" if on else (120, 88, 84)) + 34
    stage.paste(pen.image, (0, (H - BAR) * K))

    stage = stage.resize((W, H), Image.LANCZOS)
    pointer, hot = sprites
    layer = Image.new("RGBA", stage.size)
    layer.paste(pointer, (round(spot[0] - hot[0]), round(spot[1] - hot[1])))
    return Image.alpha_composite(stage, layer).convert("RGB")


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        cast = dict(pool.map(acting, dict.fromkeys(s[0] for s in SHOTS)))
        guests = list(pool.map(visitor, range(24)))
        bits = (
            small(lambda c: body.draw_maple(c, Mat.of(0, 0, 0, 1), 200, 200, 150, 0, w=9), 74 * K),
            small(lambda c: props.draw_heart(c, Mat.of(0, 0, 0, 1), 200, 210, 120, 0), 74 * K),
        )
        jobs = []
        for f in range(END):
            pose, age, _ = pointer_at(f)
            sprites = cast[pose][age % len(cast[pose])]
            jobs.append((f, sys.argv[1], sprites, guests[f % 24], bits))
        frames = list(pool.map(frame, jobs, chunksize=6))
    frames = frames[OPENING:] + frames[:OPENING]
    path = ROOT / "media" / "story.webp"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50, loop=0, quality=82, method=4)
    print(path.name, len(frames), "frames", f"{path.stat().st_size / 1e6:.2f} MB")
