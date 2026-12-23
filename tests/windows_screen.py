"""After installing, ask Windows for its own pointers and check that they are ours.

python tests/windows_screen.py folder/with/cursors picture.png
"""

import ctypes as C
import sys
from ctypes import wintypes as W
from pathlib import Path

import numpy as np
from PIL import Image
from windows import draw, frames, user

user.LoadCursorW.restype = W.HANDLE
user.LoadCursorW.argtypes = [W.HINSTANCE, C.c_void_p]

SYSTEM = {
    "01 Normal": 32512,
    "02 Help": 32651,
    "03 Working": 32650,
    "04 Busy": 32514,
    "05 Precision": 32515,
    "06 Text": 32513,
    "08 Unavailable": 32648,
    "09 Vertical": 32645,
    "10 Horizontal": 32644,
    "11 Diagonal 1": 32642,
    "12 Diagonal 2": 32643,
    "13 Move": 32646,
    "14 Alternate": 32516,
    "15 Link": 32649,
}

wrong = 0
sheet = Image.new("RGB", (7 * 72, 2 * 72), "white")
for i, (name, number) in enumerate(SYSTEM.items()):
    pointer = user.LoadCursorW(None, number)
    expected = len(frames(Path(sys.argv[1]) / f"{name}.ani"))
    count = 0
    while count < 200 and draw(pointer, 64, count) is not None:
        count += 1
    print("ok  " if count == expected else "FAIL", name, count, "of", expected, "frames")
    wrong += count != expected
    picture = draw(pointer, 64, min(20, max(count - 1, 0)))
    if picture is not None:
        sheet.paste(Image.fromarray(picture.astype(np.uint8)), (i % 7 * 72 + 4, i // 7 * 72 + 4))
sheet.save(sys.argv[2])
if wrong:
    sys.exit("Windows is not using every pointer")
