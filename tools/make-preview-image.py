#!/usr/bin/env python3
"""Builds the link-preview images shown by WhatsApp, Facebook, iMessage, etc. (1200 x 630):
  assets/og-preview-groom.jpg  from tools/source/preview-poster-groom.webp   (used by the /abinash/ pages)
  assets/og-preview-bride.jpg  from tools/source/preview-poster-bride.webp   (used by the /pari/ pages)

WhatsApp shows wide pictures (about 1.9 : 1) as a big card, but a tall picture as a tiny thumbnail. The posters are tall,
so each preview is a WIDE crop of the poster: the band with the title, both names, the date and the place, filling the
frame. The sides are padded with a soft blurred extension of the poster so the band can be a little taller than a plain
crop would allow. Kept under ~300 KB because WhatsApp ignores bigger preview images.

Run from the repo root:  python3 tools/make-preview-image.py        (needs Pillow + numpy)
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.join(os.path.dirname(__file__), "..")
W, H = 1200, 630

# which band of the poster (source pixels, top and bottom) goes into the preview
BAND = {"groom": (418, 1045), "bride": (418, 1045)}
FEATHER = 46   # px over which the sharp band melts into the blurred sides


def build(side):
    poster = Image.open(os.path.join(ROOT, "tools", "source", f"preview-poster-{side}.webp")).convert("RGB")
    y0, y1 = BAND[side]
    band = poster.crop((0, y0, poster.width, y1))
    scale = H / band.height
    bw = round(band.width * scale)
    sharp = band.resize((bw, H), Image.LANCZOS)

    # sides: the same band stretched to the full width and blurred
    wide = band.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26))
    wide = ImageEnhance.Brightness(wide).enhance(1.04)
    canvas = wide.copy()

    # the sharp band in the middle with feathered left and right edges
    x0 = (W - bw) // 2
    mask = np.ones((H, bw), dtype="float32")
    ramp = np.clip(np.arange(bw) / FEATHER, 0, 1)
    ramp = np.minimum(ramp, ramp[::-1])
    mask *= ramp[None, :]
    canvas.paste(sharp, (x0, 0), Image.fromarray((mask * 255).astype("uint8")))

    path = os.path.join(ROOT, "assets", f"og-preview-{side}.jpg")
    for q in (90, 84, 78, 72, 66):
        canvas.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(path) < 280 * 1024:
            break
    print(f"wrote assets/og-preview-{side}.jpg  {W}x{H}  {os.path.getsize(path) // 1024} KB (quality {q})")


for side in ("groom", "bride"):
    build(side)
