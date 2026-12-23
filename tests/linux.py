"""Ask libXcursor for every pointer name a desktop may use, the same way real programs do.

python3 tests/linux.py path/to/icons theme
"""

import ctypes as C
import os
import sys
from pathlib import Path

icons, theme = Path(sys.argv[1]).absolute(), sys.argv[2].encode()
os.environ["XCURSOR_PATH"] = str(icons)


class Picture(C.Structure):
    _fields_ = [
        (n, C.c_uint32) for n in ("version", "size", "width", "height", "xhot", "yhot", "delay")
    ] + [("pixels", C.POINTER(C.c_uint32))]


class Pictures(C.Structure):
    _fields_ = [("count", C.c_int), ("images", C.POINTER(C.POINTER(Picture))), ("name", C.c_char_p)]


lib = C.CDLL("libXcursor.so.1")
lib.XcursorLibraryLoadImages.restype = C.POINTER(Pictures)
lib.XcursorLibraryLoadImages.argtypes = [C.c_char_p, C.c_char_p, C.c_int]
lib.XcursorImagesDestroy.argtypes = [C.POINTER(Pictures)]

# The names from the CSS standard, plus the classic X11 ones.
wanted = """
default context-menu help pointer progress wait cell crosshair text vertical-text alias copy move
no-drop not-allowed grab grabbing e-resize n-resize ne-resize nw-resize s-resize se-resize sw-resize
w-resize ew-resize ns-resize nesw-resize nwse-resize col-resize row-resize all-scroll zoom-in zoom-out
left_ptr hand1 hand2 xterm watch left_ptr_watch fleur X_cursor crossed_circle question_arrow
sb_h_double_arrow sb_v_double_arrow
""".split()

failed = 0
for name in wanted:
    for size in (24, 32, 48, 64, 96):
        found = lib.XcursorLibraryLoadImages(name.encode(), theme, size)
        if not found or found.contents.count < 48:
            print("FAIL", name, size)
            failed += 1
            continue
        first = found.contents.images[0].contents
        inked = sum(1 for i in range(first.width * first.height) if first.pixels[i] >> 24)
        if first.size != max(size, 32) or first.delay != 50 or not inked:
            print("FAIL", name, size, "got", first.size, first.delay, inked)
            failed += 1
        lib.XcursorImagesDestroy(found)

broken = [p.name for p in (icons / "Kazuha" / "cursors").iterdir() if not p.exists()]
print(len(wanted), "names checked,", failed, "failed,", len(broken), "broken links")
if failed or broken:
    sys.exit(1)
