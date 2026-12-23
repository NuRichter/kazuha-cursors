#!/bin/sh
# Apply the cape with the command line tool inside Mousecape, read it back from macOS,
# and look at the screen.
#
#   sh tests/macos.sh Kazuha.cape
set -eu
tool=$(find app -name mousecloak -type f | head -n 1)
"$tool" apply "$1" >apply.txt || cat apply.txt
"$tool" dump after.cape >/dev/null
python3 tests/macos.py "$1" after.cape

swiftc tests/macos_screen.swift -o look
open -a TextEdit
sleep 5
./look 420 330 over-text.png
./look 960 540 over-desktop.png
