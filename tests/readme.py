"""Print the commands and download links a reader of the README would use.

python3 tests/readme.py sh           every line inside a sh block that starts with curl
python3 tests/readme.py powershell   the one line install for Windows
python3 tests/readme.py links        every link that points to a file or a page
"""

import re
import sys
from pathlib import Path

text = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
if sys.argv[1] == "links":
    print("\n".join(dict.fromkeys(re.findall(r"\]\((https://[^)]+)\)", text))))
else:
    blocks = re.findall(rf"^ *```{sys.argv[1]}\n(.*?)```", text, re.S | re.M)
    lines = [line.strip() for block in blocks for line in block.splitlines()]
    print("\n".join(line for line in lines if line.startswith(("curl", "irm"))))
