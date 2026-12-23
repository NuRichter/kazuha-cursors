"""Compare the cape we applied with the pointers macOS says it has now.

python3 tests/macos.py applied.cape dumped.cape
"""

import plistlib
import sys

applied, dumped = (plistlib.load(open(p, "rb"))["Cursors"] for p in sys.argv[1:3])
wrong = 0
for name, ours in sorted(applied.items()):
    theirs = dumped.get(name, {"FrameCount": 0, "FrameDuration": 0})
    frames, seconds = theirs["FrameCount"], theirs["FrameCount"] * theirs["FrameDuration"]
    # Intel Macs play 24 of the frames. The loop has to last just as long.
    good = frames in (ours["FrameCount"], 24)
    good = good and abs(seconds - ours["FrameCount"] * ours["FrameDuration"]) < 0.1
    print("ok  " if good else "FAIL", name, frames, "frames in", round(seconds, 2), "seconds")
    wrong += not good
print(len(applied) - wrong, "of", len(applied), "pointers are in use")
if wrong:
    sys.exit(1)
