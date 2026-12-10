"""Remove the cream/peach studio background from the Midjourney portraits.

Usage:  python3 tools/recortar.py foto-original.png images/hero-recorte.png
Same method used in the Figma version: flood fill from the top and side edges
over smooth background pixels, then a soft 2px edge.
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def cutout(src, dst, t1=34, t2=30):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    h, w, _ = a.shape
    smooth = np.asarray(im.filter(ImageFilter.BoxBlur(2))).astype(np.float32)
    tex = np.abs(a - smooth).sum(axis=2)
    mask = np.zeros((h, w), bool)
    q = deque()
    seeds = [(0, x) for x in range(w)] + [(y, 0) for y in range(int(h * 0.7))] + [(y, w - 1) for y in range(int(h * 0.7))]
    for y, x in seeds:
        if not mask[y, x]:
            mask[y, x] = True
            q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and not mask[ny, nx]:
                if np.abs(smooth[y, x] - smooth[ny, nx]).sum() < t1 / 6 and tex[ny, nx] < t2:
                    mask[ny, nx] = True
                    q.append((ny, nx))
    alpha = Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    out.save(dst)


if __name__ == "__main__":
    cutout(sys.argv[1], sys.argv[2])
