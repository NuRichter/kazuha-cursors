"""Put pointers on a real X screen and ask the X server what it is showing.

xvfb-run python3 tests/linux_screen.py path/to/icons picture.png
"""

import ctypes as C
import os
import sys
import time

import numpy as np
from PIL import Image

os.environ.update(XCURSOR_PATH=sys.argv[1], XCURSOR_THEME="Kazuha", XCURSOR_SIZE="96")


class Shown(C.Structure):
    _fields_ = [("x", C.c_short), ("y", C.c_short)]
    _fields_ += [(n, C.c_ushort) for n in ("width", "height", "xhot", "yhot")]
    _fields_ += [("serial", C.c_ulong), ("pixels", C.POINTER(C.c_ulong)), ("atom", C.c_ulong)]
    _fields_ += [("name", C.c_char_p)]


x11 = C.CDLL("libX11.so.6")
xcursor = C.CDLL("libXcursor.so.1")
xfixes = C.CDLL("libXfixes.so.3")
x11.XOpenDisplay.restype = C.c_void_p
x11.XDefaultRootWindow.argtypes = [C.c_void_p]
x11.XDefaultRootWindow.restype = C.c_ulong
x11.XDefineCursor.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong]
x11.XSync.argtypes = [C.c_void_p, C.c_int]
xcursor.XcursorLibraryLoadCursor.argtypes = [C.c_void_p, C.c_char_p]
xcursor.XcursorLibraryLoadCursor.restype = C.c_ulong
xfixes.XFixesGetCursorImage.argtypes = [C.c_void_p]
xfixes.XFixesGetCursorImage.restype = C.POINTER(Shown)

display = x11.XOpenDisplay(None)
root = x11.XDefaultRootWindow(display)
sheet = Image.new("RGB", (8 * 104, 2 * 104), (139, 154, 214))
names = """default help progress wait crosshair text pencil not-allowed
ns-resize ew-resize nwse-resize nesw-resize move up_arrow pointer copy""".split()
still = []
for i, name in enumerate(names):
    x11.XDefineCursor(display, root, xcursor.XcursorLibraryLoadCursor(display, name.encode()))
    x11.XSync(display, 0)
    seen = set()
    for _ in range(6):
        shown = xfixes.XFixesGetCursorImage(display).contents
        count = shown.width * shown.height
        argb = np.ctypeslib.as_array(shown.pixels, (count,)).astype(np.uint32)
        seen.add(argb.tobytes())
        time.sleep(0.11)
    if shown.width != 96 or len(seen) < 3:
        still.append(name)
    bgra = argb.view(np.uint8).reshape(shown.height, shown.width, 4).astype(float)
    alpha = bgra[..., 3:] / 255
    back = np.array([139, 154, 214]) * (1 - alpha)
    picture = Image.fromarray((bgra[..., 2::-1] + back).clip(0, 255).astype(np.uint8))
    sheet.paste(picture, (i % 8 * 104 + 4, i // 8 * 104 + 4))
sheet.save(sys.argv[2])
print(len(names) - len(still), "of", len(names), "pointers move on screen")
if still:
    sys.exit("Not moving: " + ", ".join(still))
