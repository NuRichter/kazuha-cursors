"""Load every pointer through Windows itself and compare what it draws with what we packed.

python tests/windows.py folder/with/cursors
"""

import ctypes as C
import io
import struct
import sys
import winreg
from ctypes import wintypes as W
from pathlib import Path

import numpy as np
from PIL import Image

user = C.WinDLL("user32")
gdi = C.WinDLL("gdi32")
user.LoadImageW.restype = W.HANDLE
user.LoadImageW.argtypes = [W.HINSTANCE, W.LPCWSTR, W.UINT, C.c_int, C.c_int, W.UINT]
user.DestroyCursor.argtypes = [W.HANDLE]
user.DrawIconEx.argtypes = [W.HDC, C.c_int, C.c_int, W.HANDLE, C.c_int, C.c_int]
user.DrawIconEx.argtypes += [W.UINT, W.HANDLE, W.UINT]
gdi.CreateCompatibleDC.restype = W.HDC
gdi.CreateCompatibleDC.argtypes = [W.HDC]
gdi.CreateDIBSection.restype = W.HANDLE
gdi.CreateDIBSection.argtypes = [W.HDC, C.c_void_p, W.UINT, C.c_void_p, W.HANDLE, W.DWORD]
gdi.SelectObject.argtypes = [W.HDC, W.HANDLE]
gdi.DeleteObject.argtypes = [W.HANDLE]
gdi.DeleteDC.argtypes = [W.HDC]


def frames(path):
    data = path.read_bytes()
    at, out = data.index(b"fram") + 4, []
    while data[at : at + 4] == b"icon":
        length = struct.unpack("<I", data[at + 4 : at + 8])[0]
        out.append(data[at + 8 : at + 8 + length])
        at += 8 + length + (length & 1)
    return out


def pictures(frame):
    for i in range(struct.unpack("<H", frame[4:6])[0]):
        fields = struct.unpack("<BBBBHHII", frame[6 + 16 * i : 22 + 16 * i])
        length, offset = fields[6:]
        yield fields[0], Image.open(io.BytesIO(frame[offset : offset + length]))


def draw(cursor, size, step):
    """The given animation step on white, or None when Windows says there is no such step."""
    dc = gdi.CreateCompatibleDC(None)
    header = struct.pack("<IiiHHIIiiII", 40, size, -size, 1, 32, 0, 0, 0, 0, 0, 0)
    bits = C.c_void_p()
    bitmap = gdi.CreateDIBSection(dc, header, 0, C.byref(bits), None, 0)
    old = gdi.SelectObject(dc, bitmap)
    buffer = (C.c_ubyte * (size * size * 4)).from_address(bits.value)
    view = np.frombuffer(buffer, np.uint8).reshape(size, size, 4)
    view[:] = 255
    ok = user.DrawIconEx(dc, 0, 0, cursor, size, size, step, None, 3)
    result = view[..., [2, 1, 0]].astype(float) if ok else None
    gdi.SelectObject(dc, old)
    gdi.DeleteObject(bitmap)
    gdi.DeleteDC(dc)
    return result


def main():
    # With a pointer size of 64, a program that asks for 32 is given the 64 pixel picture.
    # Ask for proportionally less, so that every packed picture gets its turn.
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors") as key:
        try:
            base = winreg.QueryValueEx(key, "CursorBaseSize")[0]
        except FileNotFoundError:
            base = 32
    print("pointer size of this system:", base)

    failed = 0
    files = sorted(Path(sys.argv[1]).glob("*.ani"))
    for path in files:
        packed, worst = frames(path), 0
        for step in (0, len(packed) // 2, len(packed) - 1):
            for size, picture in pictures(packed[step]):
                asked = size * 32 // base
                cursor = user.LoadImageW(None, str(path), 2, asked, asked, 0x10)
                drawn = draw(cursor, size, step) if cursor else None
                if drawn is None:
                    worst = 255
                    continue
                rgba = np.asarray(picture).astype(float)
                alpha = rgba[..., 3:] / 255
                worst = max(worst, np.abs(drawn - rgba[..., :3] * alpha - 255 * (1 - alpha)).max())
                user.DestroyCursor(cursor)
        good = worst <= 3
        failed += not good
        print("ok  " if good else "FAIL", path.name, len(packed), "frames")

    if failed or len(files) != 16:
        sys.exit("Windows did not accept every pointer")


if __name__ == "__main__":
    main()
