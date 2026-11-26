#!/usr/bin/env python3
"""Prepare product cutouts for the S26 Ultra vs Pixel 11 Pro XL carousel.

Sources: Samsung India buy page, Google Store Pixel 11 Pro page.
No AI image generation. Google's product PNGs already carry alpha; the
Samsung white-background crops and the coral Pixel JPEG get a flat-colour
flood fill.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")


def cutout(path, tol=28, crop=None, feather=0.8):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    arr = np.array(im)
    h, w, _ = arr.shape
    border = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]])
    bg = np.median(border, axis=0)

    # Pad with the studio colour so the background is one connected region even
    # when the product touches the crop edge.
    pad = 8
    padded = Image.new("RGB", (w + pad * 2, h + pad * 2), tuple(int(v) for v in bg))
    padded.paste(im, (pad, pad))
    parr = np.array(padded)
    dist = np.sqrt(((parr.astype(np.float32) - bg) ** 2).sum(axis=2))
    mask = Image.fromarray(np.where(dist < tol, 255, 0).astype(np.uint8), "L").copy()
    ph, pw = mask.height, mask.width
    for xy in [(0, 0), (pw - 1, 0), (0, ph - 1), (pw - 1, ph - 1)]:
        if mask.getpixel(xy) == 255:
            ImageDraw.floodfill(mask, xy, 128, thresh=0)
    alpha = np.where(np.array(mask) == 128, 0, 255).astype(np.uint8)
    out = Image.fromarray(np.dstack([parr, alpha]), "RGBA")
    if feather:
        out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(feather)))
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def trim(im):
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def save(im, name):
    path = os.path.join(A, name)
    im.save(path)
    print(name, im.size)
    return im


# ---- Samsung: white-background buy-page lineup -------------------------------
buy = Image.open(os.path.join(A, "samsung_buy.jpg")).convert("RGB")
trio = buy.crop((420, 168, 1165, 832))
front = buy.crop((428, 168, 690, 832))
pink = buy.crop((660, 168, 918, 832))
silver = buy.crop((888, 168, 1165, 832))
pink_top = pink.crop((0, 0, 258, 330))

for im, name in [(trio, "s26_trio_raw.png"), (front, "s26_front_raw.png"),
                 (pink, "s26_pink_raw.png"), (silver, "s26_silver_raw.png"),
                 (pink_top, "s26_camera_raw.png")]:
    im.save(os.path.join(A, name))

save(cutout(os.path.join(A, "s26_trio_raw.png"), tol=14), "s26_trio.png")
save(cutout(os.path.join(A, "s26_front_raw.png"), tol=14), "s26_front.png")
pink_cut = cutout(os.path.join(A, "s26_pink_raw.png"), tol=14)
save(pink_cut, "s26_pink.png")
save(cutout(os.path.join(A, "s26_silver_raw.png"), tol=14), "s26_silver.png")
# Camera detail from the *cutout* (no white studio background survives).
save(trim(pink_cut.crop((10, 26, 242, 310))), "s26_camera.png")

# ---- Pixel: official transparent PNGs ---------------------------------------
pair_green = trim(Image.open(os.path.join(A, "pixel_pair_green.jpg")).convert("RGBA"))
save(pair_green, "pixel_pair.png")

pair_white = trim(Image.open(os.path.join(A, "pixel_pair_white.jpg")).convert("RGBA"))
save(pair_white, "pixel_pair_white.png")

fronts = Image.open(os.path.join(A, "pixel_fronts.jpg")).convert("RGBA")
left_front = trim(fronts.crop((100, 28, 240, 334)))
save(left_front, "pixel_front.png")

# coral Pixel back (JPEG, flat studio pink) -> cutout
coral = cutout(os.path.join(A, "pixel_coral.jpg"), tol=22)
save(coral, "pixel_back.png")
save(trim(coral.crop((0, 0, coral.width, 310))), "pixel_camera.png")

# ---- preview ---------------------------------------------------------------
names = ["s26_trio.png", "s26_front.png", "s26_camera.png", "s26_silver.png",
         "pixel_pair.png", "pixel_front.png", "pixel_camera.png", "pixel_back.png",
         "pixel_pair_white.png"]
cw, ch = 320, 400
sheet = Image.new("RGB", (len(names) * cw, ch + 28), (247, 248, 250))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(os.path.join(A, n)).convert("RGBA")
    im.thumbnail((cw - 24, ch - 24))
    x = i * cw + (cw - im.width) // 2
    y = (ch - im.height) // 2
    sheet.paste(im, (x, y), im)
    d.text((i * cw + 6, ch + 6), n, fill=(30, 30, 30))
sheet.save(os.path.join(HERE, "asset_preview.jpg"), quality=92)
print("preview", sheet.size)
