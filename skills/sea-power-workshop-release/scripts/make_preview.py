#!/usr/bin/env python3
"""Make a Steam Workshop preview image that fits under a size limit (default 1 MB).

    python make_preview.py artwork.png preview.jpg [--max-bytes 1000000] [--max-side 1920] [--square]

Needs Pillow (pip install pillow). Converts to JPEG, lowers quality step by step
(92 -> 70) and then scales down until the file fits. --square centre-crops to 1:1 first.
Never overwrites an existing file.
"""
import argparse
import io
import sys
from pathlib import Path

from PIL import Image


def encode(img, quality):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--max-bytes", type=int, default=1_000_000)
    ap.add_argument("--max-side", type=int, default=1920)
    ap.add_argument("--square", action="store_true")
    a = ap.parse_args()
    if a.dst.exists():
        sys.exit(f"Refusing to overwrite {a.dst}")

    img = Image.open(a.src)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (0, 0, 0))
        bg.paste(img, mask=img.split()[-1])
        img = bg
    else:
        img = img.convert("RGB")
    if a.square:
        side = min(img.size)
        left, top = (img.width - side) // 2, (img.height - side) // 2
        img = img.crop((left, top, left + side, top + side))
    if max(img.size) > a.max_side:
        img.thumbnail((a.max_side, a.max_side), Image.LANCZOS)

    while True:
        for q in (92, 88, 84, 80, 75, 70):
            data = encode(img, q)
            if len(data) <= a.max_bytes:
                a.dst.parent.mkdir(parents=True, exist_ok=True)
                a.dst.write_bytes(data)
                print(f"{a.dst}: {img.width}x{img.height}, quality {q}, {len(data) / 1000:.0f} kB")
                return
        if max(img.size) < 256:
            sys.exit("Could not get under the limit without going below 256 px")
        img = img.resize((int(img.width * 0.85), int(img.height * 0.85)), Image.LANCZOS)


if __name__ == "__main__":
    main()
