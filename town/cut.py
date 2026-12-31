"""Cut the renders into one tile per building, put up the signs, and save them for the page.

  blender -b -P town/cut.py -- RENDER_DIR SIGN_DIR [district ...]

For each repository, in assets/town/:
  NAME-day.webp, NAME-night.webp            standing still, flag down
  NAME-day-live.webp, NAME-night-live.webp  flag up and moving, for a repository I pushed to lately
  NAME-flag.webp                            flag up but still, for readers who asked for less motion
Runs in Blender's Python because that has numpy and an image library; uses cwebp and img2webp.
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import OpenImageIO as oiio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import words

OUT = HERE.parent / "assets" / "town"
FRAME_MS, HERO_MS = 110, 90


def load(p):
    spec = oiio.ImageSpec()
    spec["oiio:UnassociatedAlpha"] = 1
    f = oiio.ImageInput.open(str(p), spec)
    if not f:
        raise SystemExit(f"cannot read {p}: {oiio.geterror()}")
    a = f.read_image(format="uint8")
    f.close()
    return a.copy()


def save(p, a):
    a = np.ascontiguousarray(a)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], "uint8")
    spec["oiio:UnassociatedAlpha"] = 1
    spec["png:compressionLevel"] = 1
    f = oiio.ImageOutput.create(str(p))
    f.open(str(p), spec)
    f.write_image(a)
    f.close()


def grow(m, r):
    """Widen a mask by r pixels each way."""
    for ax in (0, 1):
        c = np.cumsum(np.pad(m.astype(np.int32), [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)]), axis=ax)
        n = m.shape[ax]
        m = (np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, np.arange(n), ax)) > 0
    return m


def calm(frames, level=14, edge=3):
    """Pixels that only shimmer with render noise are held still, so nothing flickers and the file stays small."""
    ref = np.median(np.stack(frames[::max(1, len(frames) // 7)]), axis=0).astype(np.uint8)
    out = []
    for f in frames:
        d = np.abs(f.astype(np.int16) - ref).max(axis=2) > level
        out.append(np.where(grow(d, edge)[..., None], f, ref))
    return out


def sign(a, s):
    h, w = s.shape[:2]
    y, x = a.shape[0] - h - 14, (a.shape[1] - w) // 2
    a = a.copy()
    a[y:y + h, x:x + w, :3], a[y:y + h, x:x + w, 3] = s[..., :3], 255
    return a


def still(a, dst, q=80):
    with tempfile.TemporaryDirectory() as t:
        save(f"{t}/a.png", a)
        subprocess.run(["cwebp", "-quiet", "-q", str(q), "-alpha_q", "85", "-m", "6", f"{t}/a.png", "-o", str(dst)], check=True)


def moving(frames, dst, ms, q=66):
    with tempfile.TemporaryDirectory() as t:
        names = []
        for i, a in enumerate(frames):
            names.append(f"{t}/{i:03d}.png")
            save(names[-1], a)
        subprocess.run(["img2webp", "-loop", "0", "-kmax", "0", "-lossy", "-q", str(q), "-m", "4", "-d", str(ms), *names, "-o", str(dst)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    src, signs, only = Path(a[0]), Path(a[1]), a[2:]
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    pool = ThreadPoolExecutor(10)
    for street, *_ in words.STREETS:
        if only and street not in only:
            continue
        geo = json.loads((src / f"{street}.json").read_text())
        names = [k for k, v in words.PLACES.items() if v[0] == street]
        w, e = geo["px"], geo["edges"]
        rects = {n: ((e[-2], e[-1], 0, w) if n == "rag-in-rust-course" else
                     (e[i // 2], e[i // 2 + 1], (i % 2) * (w // 2), (i % 2 + 1) * (w // 2))) for i, n in enumerate(names)}
        for mode in ("day", "night"):
            base = load(src / f"{street}-{mode}-still.png")
            paths = sorted(src.glob(f"{street}-{mode}-[0-9]*.png"))
            frames = list(pool.map(load, paths))
            for n, (y0, y1, x0, x1) in rects.items():
                s = load(signs / f"{n}.png")
                # the foot of the street hangs below the last row: keep the sign on the ground, not on the cliff
                foot = {"works": 1, "rust": 1, "quay": 1, "pier": 1}[street] if y1 == e[-1] else 0
                lift = round(foot * (72 if n != "rag-in-rust-course" else 150))
                def plate(im, s=s, lift=lift):
                    return np.concatenate([sign(im[:im.shape[0] - lift], s), im[im.shape[0] - lift:]]) if lift else sign(im, s)
                jobs.append(pool.submit(still, plate(base[y0:y1, x0:x1]), OUT / f"{n}-{mode}.webp"))
                if frames:
                    fr = [plate(f) for f in calm([f[y0:y1, x0:x1] for f in frames])]
                    jobs.append(pool.submit(moving, fr, OUT / f"{n}-{mode}-live.webp", FRAME_MS))
                    if mode == "day":
                        jobs.append(pool.submit(still, fr[0], OUT / f"{n}-flag.webp"))
    if not only or "town" in only:
        for mode in ("day", "night"):
            still(load(src / f"line-{mode}.png"), OUT / f"line-{mode}.webp", 84)
            paths = sorted(src.glob(f"town-{mode}-[0-9]*.png"))
            frames = calm(list(pool.map(load, paths)), 24, 2)
            jobs.append(pool.submit(moving, frames, OUT / f"town-{mode}.webp", HERO_MS, 50))
            if mode == "day":
                jobs.append(pool.submit(still, frames[0], OUT / "town-still.webp", 82))
    for j in jobs:
        j.result()
    print(len(jobs), "pictures,", round(sum(p.stat().st_size for p in OUT.glob("*.webp")) / 1e6, 1), "MB in", OUT.name)


main()
