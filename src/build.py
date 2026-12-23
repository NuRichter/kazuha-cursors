"""Render every pose and pack it for Windows, Linux and macOS.

python src/build.py                 all poses, packages in dist/
python src/build.py normal busy     only these poses, no packages
"""

import io
import os
import shutil
import sys
import tarfile
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from engine import C, finish
from formats import FRAME_MS, ani, cape, cur, png, write_cape, xcursor
from names import MACOS, POSES, XCURSOR
from states import FRAMES, Scene

ROOT = Path(__file__).resolve().parent.parent
WORK, DIST, MEDIA = ROOT / "build", ROOT / "dist", ROOT / "media" / "poses"

WINDOWS_SIZES = (32, 40, 48, 60, 64, 80, 96, 128)
LINUX_SIZES = (32, 48, 64, 96)
MAC_SIZES = (32, 64, 160)  # 1x, 2x and 5x of a 32 point cursor
PREVIEW = 224
# Small cursors get a bigger symbol, so the arrow stays easy to see.
SYMBOL_SCALE = {32: 1.35, 40: 1.35, 48: 1.12, 60: 1.12, 64: 1.12}


def spot(scene, size):
    return int(scene.hot[0] * size / C), int(scene.hot[1] * size / C)


def render(pose):
    cv2.setNumThreads(1)
    started = time.time()
    scene, count = Scene(pose), FRAMES[pose]
    frames = {s: [] for s in WINDOWS_SIZES}
    mac = {s: [] for s in MAC_SIZES}
    spots, preview = {}, []
    for i in range(count):
        for scale in (1.35, 1.12, 1.0):
            layers = scene.frame(i / count, scale)
            for s in WINDOWS_SIZES:
                if SYMBOL_SCALE.get(s, 1.0) == scale:
                    frames[s].append(finish(*[x.copy() for x in layers], s))
                    spots[s] = spot(scene, s)
            if scale == 1.35:
                for s in MAC_SIZES:
                    mac[s].append(finish(*[x.copy() for x in layers], s))
                mac_spot = (scene.hot[0] * 32 / C, scene.hot[1] * 32 / C)
            if scale == 1.0:
                preview.append(Image.fromarray(finish(*layers, PREVIEW)))

    (WORK / "windows").mkdir(parents=True, exist_ok=True)
    (WORK / "linux").mkdir(parents=True, exist_ok=True)
    (WORK / "macos").mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    packed = [
        cur([frames[s][i] for s in WINDOWS_SIZES], [spots[s] for s in WINDOWS_SIZES])
        for i in range(count)
    ]
    (WORK / "windows" / f"{POSES[pose]}.ani").write_bytes(ani(packed))
    linux = {s: frames[s] for s in LINUX_SIZES}
    (WORK / "linux" / pose).write_bytes(xcursor(linux, spots))
    for name, picks in (("full", range(count)), ("24", [i * count // 24 for i in range(24)])):
        strips = {str(s): png(np.concatenate([mac[s][i] for i in picks])) for s in MAC_SIZES}
        blobs = {k: np.frombuffer(v, np.uint8) for k, v in strips.items()}
        np.savez(WORK / "macos" / f"{pose}-{name}.npz", spot=mac_spot, count=len(picks), **blobs)
    preview[0].save(
        MEDIA / f"{pose}.webp",
        save_all=True,
        append_images=preview[1:],
        duration=FRAME_MS,
        loop=0,
        quality=80,
        method=5,
    )
    return f"{pose:12s} {count} frames, {time.time() - started:.0f} s"


def build_cape(kind, path, name):
    cursors = {}
    for pose, idents in MACOS.items():
        d = np.load(WORK / "macos" / f"{pose}-{kind}.npz")
        strips = [d[str(s)].tobytes() for s in MAC_SIZES]
        for ident in idents:
            cursors[ident] = (int(d["count"]), d["spot"], strips)
    result = cape(
        cursors, name, "com.nurichter.kazuha" + ("" if kind == "full" else ".24"), "NuRichter"
    )
    for pose, idents in MACOS.items():
        for ident in idents:
            entry = result["Cursors"][ident]
            entry["FrameDuration"] = FRAMES[pose] * FRAME_MS / 1000 / entry["FrameCount"]
    write_cape(path, result)


def add_tree(archive, folder, prefix):
    for f in sorted(folder.rglob("*")):
        if f.is_file():
            archive.write(f, f"{prefix}/{f.relative_to(folder).as_posix()}")


def package():
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    packaging = ROOT / "packaging"
    # PNG is already compressed, so the zip only has to hold things together.
    with zipfile.ZipFile(DIST / "Kazuha-Windows.zip", "w", zipfile.ZIP_DEFLATED) as z:
        add_tree(z, WORK / "windows", "Kazuha-Windows/cursors")
        add_tree(z, packaging / "windows", "Kazuha-Windows")

    def text(tar, name, data, mode=0o644):
        info = tarfile.TarInfo(name)
        info.size, info.mode, info.mtime = len(data), mode, int(time.time())
        tar.addfile(info, io.BytesIO(data))

    with tarfile.open(DIST / "Kazuha-Linux.tar.xz", "w:xz") as tar:
        for f in ("index.theme", "cursor.theme"):
            text(tar, f"Kazuha/{f}", (packaging / "linux" / f).read_bytes())
        for pose, names in XCURSOR.items():
            real, *links = names.split()
            text(tar, f"Kazuha/cursors/{real}", (WORK / "linux" / pose).read_bytes())
            for link in links:
                info = tarfile.TarInfo(f"Kazuha/cursors/{link}")
                info.type, info.linkname, info.mode = tarfile.SYMTYPE, real, 0o777
                tar.addfile(info)

    build_cape("full", WORK / "Kazuha.cape", "Kazuha")
    build_cape("24", WORK / "Kazuha for older Macs.cape", "Kazuha (24 frames)")
    with zipfile.ZipFile(DIST / "Kazuha-macOS.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("Kazuha.cape", "Kazuha for older Macs.cape"):
            z.write(WORK / f, f"Kazuha-macOS/{f}")
        add_tree(z, packaging / "macos", "Kazuha-macOS")
    for f in sorted(DIST.iterdir()):
        print(f"{f.name:24s} {f.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    poses = [a for a in sys.argv[1:] if a in POSES] or list(POSES)
    if "--package" not in sys.argv:
        with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 4) * 3 // 4))) as pool:
            for line in pool.map(render, poses):
                print(line, flush=True)
    if len(poses) == len(POSES):
        package()
