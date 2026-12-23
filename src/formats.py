"""Writers for the three cursor formats: ANI (Windows), Xcursor (Linux, BSD) and cape (macOS)."""

import io
import plistlib
import struct

import numpy as np
from PIL import Image

FRAME_MS = 50


def png(pixels):
    out = io.BytesIO()
    Image.fromarray(pixels).save(out, "PNG", optimize=True)
    return out.getvalue()


# ---------- Windows ----------
def cur(images, hotspots):
    """One frame holding the same picture in several sizes, smallest first."""
    blobs = [png(i) for i in images]
    offset = 6 + 16 * len(images)
    head = struct.pack("<HHH", 0, 2, len(images))
    for pixels, (hx, hy), blob in zip(images, hotspots, blobs):
        # Windows reads this offset as 16 bit inside an ANI. One byte past 65535 and the
        # whole file is refused without an error, so fail here where we can see it.
        if offset > 0xFFFF:
            raise ValueError(f"image offset {offset} does not fit in 16 bits")
        size = pixels.shape[0] % 256
        head += struct.pack("<BBBBHHII", size, size, 0, 0, hx, hy, len(blob), offset)
        offset += len(blob)
    return head + b"".join(blobs)


def ani(frames):
    """RIFF container. Durations are in jiffies, and 3 jiffies are 50 ms."""
    n = len(frames)
    body = b"ACON" + b"anih" + struct.pack("<I9I", 36, 36, n, n, 0, 0, 32, 1, 3, 1)
    icons = b"fram"
    for f in frames:
        icons += b"icon" + struct.pack("<I", len(f)) + f + b"\0" * (len(f) & 1)
    body += b"LIST" + struct.pack("<I", len(icons)) + icons
    return b"RIFF" + struct.pack("<I", len(body)) + body


# ---------- Linux and BSD ----------
def xcursor(frames_by_size, hotspots):
    """frames_by_size: {size: [RGBA pixels, ...]}. Pixels are stored premultiplied, as BGRA."""
    chunks = [(s, f) for s in sorted(frames_by_size) for f in frames_by_size[s]]
    position = 16 + 12 * len(chunks)
    toc, data = bytearray(), bytearray()
    for size, pixels in chunks:
        rgba = pixels.astype(np.uint16)
        rgb = (rgba[..., :3] * rgba[..., 3:] + 127) // 255
        bgra = np.dstack([rgb[..., ::-1], rgba[..., 3]]).astype(np.uint8).tobytes()
        hx, hy = hotspots[size]
        chunk = struct.pack("<9I", 36, 0xFFFD0002, size, 1, size, size, hx, hy, FRAME_MS) + bgra
        toc += struct.pack("<III", 0xFFFD0002, size, position + len(data))
        data += chunk
    return struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(chunks)) + bytes(toc + data)


# ---------- macOS ----------
def cape(cursors, name, identifier, author):
    """cursors: {system id: (frame count, hotspot in points, [filmstrip png, ...])}."""
    entries = {}
    for ident, (count, (hx, hy), strips) in cursors.items():
        entries[ident] = {
            "FrameCount": count,
            "FrameDuration": 0.0,
            "HotSpotX": min(float(hx), 31.99),
            "HotSpotY": min(float(hy), 31.99),
            "PointsWide": 32.0,
            "PointsHigh": 32.0,
            "Representations": strips,
        }
    return {
        "Author": author,
        "CapeName": name,
        "CapeVersion": 1.0,
        "Cloud": False,
        "Cursors": entries,
        "HiDPI": True,
        "Identifier": identifier,
        "MinimumVersion": 2.0,
        "Version": 2.0,
    }


def write_cape(path, cape_dict):
    with open(path, "wb") as f:
        plistlib.dump(cape_dict, f, fmt=plistlib.FMT_BINARY)
