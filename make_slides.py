#!/usr/bin/env python3
"""
ANDROID KINGS — 5-slide 4:5 carousel (1080x1350)
Galaxy S26 Ultra vs Pixel 11 Pro XL. Code-rendered with Pillow from official
product images. No AI image generation.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "out")
FONT_PATH = os.path.join(ASSETS, "Inter.ttf")

W, H = 1080, 1350

BG = (5, 5, 6)
INK = (243, 245, 248)
MUT = (139, 145, 155)
DIM = (93, 99, 109)
BLUE = (90, 169, 248)     # Samsung
CORAL = (255, 138, 112)   # Pixel
PANEL = (12, 14, 18)
LINE = (30, 35, 43)
CARD_TOP = (248, 249, 251)
CARD_BOTTOM = (235, 238, 243)

WEIGHTS = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}
_font_cache = {}


def F(size, weight="Regular", opsz=None):
    key = (size, weight, opsz)
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        if opsz is not None:
            f.set_variation_by_axes([opsz, WEIGHTS[weight]])
        else:
            f.set_variation_by_name(weight)
    except Exception:
        pass
    _font_cache[key] = f
    return f


def text_width(text, font, tracking=0.0):
    if not text:
        return 0.0
    return sum(font.getlength(c) for c in text) + tracking * (len(text) - 1)


def draw_text(img, text, x, y, font, fill, tracking=0.0, anchor="lt"):
    d = ImageDraw.Draw(img)
    tw = text_width(text, font, tracking)
    if anchor[0] == "c":
        x -= tw / 2
    elif anchor[0] == "r":
        x -= tw
    hb = font.getbbox("H")
    cap_h = hb[3] - hb[1]
    if anchor[1] == "t":
        baseline = y + cap_h
    elif anchor[1] == "m":
        baseline = y + cap_h / 2
    else:
        baseline = y
    cx = float(x)
    for ch in text:
        d.text((cx, baseline), ch, font=font, fill=fill, anchor="ls")
        cx += font.getlength(ch) + tracking
    return tw


def blend(c1, c2, a):
    return tuple(int(round(c1[i] * (1 - a) + c2[i] * a)) for i in range(3))


def vgrad(w, h, top, bottom):
    col = Image.new("RGB", (1, h))
    for yy in range(h):
        t = yy / max(1, h - 1)
        col.putpixel((0, yy), tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(3)))
    return col.resize((w, h), Image.Resampling.BILINEAR)


def hgrad(w, h, left, right):
    row = Image.new("RGB", (w, 1))
    for xx in range(w):
        t = xx / max(1, w - 1)
        row.putpixel((xx, 0), tuple(int(round(left[i] + (right[i] - left[i]) * t)) for i in range(3)))
    return row.resize((w, h), Image.Resampling.BILINEAR)


def round_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def rounded_fill(w, h, r, fill):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=fill + (255,))
    return layer


def make_bg(accent=BLUE, intensity=0.10):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.50) / (W * 0.62)) ** 2 + ((yy - H * 0.14) / (H * 0.46)) ** 2)
    g = np.clip(1 - d, 0, 1) ** 2
    arr = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    arr += np.array(accent, np.float32)[None, None, :] * g[:, :, None] * intensity
    dv = np.sqrt(((xx - W * 0.5) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2)
    v = np.clip((dv - 0.55) / 0.65, 0, 1) ** 2 * 0.42
    arr *= (1 - v[:, :, None])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def fit(im, max_w, max_h):
    r = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.Resampling.LANCZOS)


def product_card(w, h, radius, img, max_w, max_h, bottom_pad=26):
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    card.paste(vgrad(w, h, CARD_TOP, CARD_BOTTOM), (0, 0), round_mask(w, h, radius))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, outline=(255, 255, 255, 42), width=1)

    im = fit(img, max_w, max_h)
    px = (w - im.width) // 2
    py = h - bottom_pad - im.height

    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    cx = w // 2
    sd.ellipse([cx - 150, py + im.height - 18, cx + 150, py + im.height + 22], fill=(10, 12, 16, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    card = Image.alpha_composite(card, sh)
    card.alpha_composite(im, (px, py))
    return card


def top_bar(canvas, idx):
    d = ImageDraw.Draw(canvas)
    d.rectangle([64, 55, 71, 62], fill=BLUE)
    brand_w = draw_text(canvas, "ANDROID KINGS", 82, 47, F(19, "Medium"), (168, 173, 181), tracking=2.1)
    draw_text(canvas, "· EP 02", 82 + brand_w + 12, 47, F(19, "Medium"), (93, 99, 109), tracking=2.1)
    draw_text(canvas, f"{idx:02d} / 05", 1016, 47, F(19, "Medium"), (110, 116, 125), tracking=1.2, anchor="rt")


def headline(canvas, line1, line2, y=118, size=100, accent=BLUE):
    f = F(size, "Medium", 32)
    draw_text(canvas, line1, 64, y, f, INK, tracking=-2.6)
    draw_text(canvas, line2, 64, y + 108, f, accent, tracking=-2.6)


def subtitle(canvas, text, y=350, color=MUT, size=22):
    f = F(size, "Medium")
    tw = text_width(text, f, 2.2)
    if tw > 952:
        size = max(14, int(size * 952 / tw))
        f = F(size, "Medium")
    draw_text(canvas, text, 64, y, f, color, tracking=2.2)


def bottom_bar(canvas, text, y=1240, h=78):
    w = 952
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bar.paste(hgrad(w, h, (10, 23, 38), (60, 40, 34)), (0, 0), round_mask(w, h, h // 2))
    d = ImageDraw.Draw(bar)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, outline=(255, 255, 255, 20), width=1)
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).rounded_rectangle([1, 1, w - 2, h // 2], radius=h // 2, fill=(255, 255, 255, 10))
    bar = Image.alpha_composite(bar, sheen)
    canvas.alpha_composite(bar, (64, y))
    draw_text(canvas, text, 540, y + h // 2 - 1, F(20, "Medium"), (241, 246, 252),
              tracking=2.0, anchor="cm")


def labels(canvas, y, left_name, left_sub, right_name, right_sub, name_size=27, sub_size=18):
    draw_text(canvas, left_name, 64, y, F(name_size, "SemiBold"), INK, tracking=0.4)
    draw_text(canvas, right_name, 560, y, F(name_size, "SemiBold"), INK, tracking=0.4)
    draw_text(canvas, left_sub, 64, y + name_size + 10, F(sub_size, "Regular"), MUT, tracking=1.0)
    draw_text(canvas, right_sub, 560, y + name_size + 10, F(sub_size, "Regular"), MUT, tracking=1.0)


def source(canvas, text, y=1218):
    draw_text(canvas, text, 540, y, F(12, "Medium"), (96, 102, 112), tracking=1.1, anchor="ct")


def rule(canvas, y, x1=64, x2=1016, color=LINE):
    ImageDraw.Draw(canvas).line([(x1, y), (x2, y)], fill=color, width=1)


def data_two_col(canvas, left_big, right_big, left_sub, right_sub,
                 third_left=None, third_right=None, big_size=48, y=1052):
    rule(canvas, y)
    ImageDraw.Draw(canvas).line([(540, y + 12), (540, y + 142)], fill=LINE, width=1)
    draw_text(canvas, "SAMSUNG", 64, y + 14, F(16, "SemiBold"), BLUE, tracking=2.2)
    draw_text(canvas, "PIXEL", 560, y + 14, F(16, "SemiBold"), CORAL, tracking=2.2)
    draw_text(canvas, left_big, 64, y + 38, F(big_size, "SemiBold", 32), INK, tracking=-0.6)
    draw_text(canvas, right_big, 560, y + 38, F(big_size, "SemiBold", 32), INK, tracking=-0.6)
    draw_text(canvas, left_sub, 64, y + 38 + big_size + 10, F(17, "Regular"), MUT, tracking=0.8)
    draw_text(canvas, right_sub, 560, y + 38 + big_size + 10, F(17, "Regular"), MUT, tracking=0.8)
    if third_left:
        draw_text(canvas, third_left, 64, y + 128, F(16, "Medium"), DIM, tracking=0.5)
    if third_right:
        draw_text(canvas, third_right, 560, y + 128, F(16, "Medium"), DIM, tracking=0.5)


def load(name):
    return Image.open(os.path.join(ASSETS, name)).convert("RGBA")


# ---------------------------------------------------------------- slides
def slide_1():
    canvas = make_bg(BLUE, 0.10)
    top_bar(canvas, 1)
    headline(canvas, "TWO KINGS.", "ONE THRONE.")
    subtitle(canvas, "THE ULTIMATE ANDROID SHOWDOWN")

    card_w, card_h, cy = 456, 640, 420
    canvas.alpha_composite(product_card(card_w, card_h, 34, load("s26_trio.png"), 412, 566), (64, cy))
    canvas.alpha_composite(product_card(card_w, card_h, 34, load("pixel_pair.png"), 412, 566), (560, cy))

    labels(canvas, 1088,
           "GALAXY S26 ULTRA", "SNAPDRAGON 8 ELITE GEN 5  ·  214G",
           "PIXEL 11 PRO XL", "TENSOR G6  ·  ANDROID 17  ·  226G",
           name_size=28, sub_size=19)
    draw_text(canvas, "INDIA · NOV 2026", 540, 1174, F(15, "Medium"), (78, 84, 94),
              tracking=3.0, anchor="ct")
    bottom_bar(canvas, "SWIPE TO SEE THE FIGHT  →")
    return canvas


def slide_2():
    canvas = make_bg(BLUE, 0.09)
    top_bar(canvas, 2)
    headline(canvas, "ZOOM.", "OR NOTHING.")
    subtitle(canvas, "ROUND 01 · 200MP vs 50MP")

    card_w, card_h, cy = 456, 540, 420
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("s26_camera.png"), 400, 444), (64, cy))
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("pixel_camera.png"), 400, 444), (560, cy))

    labels(canvas, 976,
           "GALAXY S26 ULTRA", "200MP WIDE  ·  5x + 3x TELE",
           "PIXEL 11 PRO XL", "50MP WIDE  ·  48MP TELE",
           name_size=27, sub_size=18)
    data_two_col(canvas, "200MP", "50MP",
                 "4 REAR LENSES  ·  F/1.4 WIDE", "3 REAR LENSES  ·  1/1.3″ WIDE",
                 "5x + 3x optical  ·  100x digital", "5x tele  ·  120x Pro Zoom",
                 big_size=48, y=1052)
    source(canvas, "SAMSUNG INDIA · GOOGLE STORE INDIA · 26.11.26")
    bottom_bar(canvas, "CAMERA: SAMSUNG — MORE LENSES  →")
    return canvas


def slide_3():
    canvas = make_bg(BLUE, 0.09)
    top_bar(canvas, 3)
    headline(canvas, "BIG. BRIGHT.", "BORDERLESS.")
    subtitle(canvas, "ROUND 02 · 6.9″ vs 6.8″")

    card_w, card_h, cy = 456, 540, 420
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("s26_front.png"), 350, 470), (64, cy))
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("pixel_front.png"), 350, 470), (560, cy))

    labels(canvas, 976,
           "GALAXY S26 ULTRA", "QHD+  ·  120Hz  ·  PRIVACY DISPLAY",
           "PIXEL 11 PRO XL", "SUPER ACTUA  ·  120Hz  ·  HILIGHT",
           name_size=27, sub_size=18)
    data_two_col(canvas, "6.9″", "6.8″",
                 "QHD+ AMOLED  ·  2,600 NITS", "SUPER ACTUA  ·  3,600 NITS",
                 "Dynamic AMOLED 2X  ·  S Pen", "Gorilla Glass Victus 2",
                 big_size=52, y=1052)
    source(canvas, "SAMSUNG INDIA · GOOGLE STORE INDIA · 26.11.26")
    bottom_bar(canvas, "DISPLAY: PIXEL — 3,600 NITS  →")
    return canvas


def slide_4():
    canvas = make_bg(BLUE, 0.09)
    top_bar(canvas, 4)
    headline(canvas, "ALL DAY.", "ALL NIGHT.")
    subtitle(canvas, "ROUND 03 · 5,000 vs 5,115 mAh")

    card_w, card_h, cy = 456, 540, 420
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("s26_silver.png"), 370, 470), (64, cy))
    canvas.alpha_composite(product_card(card_w, card_h, 32, load("pixel_pair_white.png"), 400, 470), (560, cy))

    labels(canvas, 976,
           "GALAXY S26 ULTRA", "5,000 mAh  ·  60W WIRED",
           "PIXEL 11 PRO XL", "5,115 mAh  ·  45W WIRED",
           name_size=27, sub_size=18)
    data_two_col(canvas, "5,000", "5,115",
                 "mAh  ·  60W  ·  75% IN ~30 MIN", "mAh  ·  45W  ·  75% IN ~30 MIN",
                 "31h video playback (Samsung)", "30+ hours battery life (Google)",
                 big_size=50, y=1052)
    source(canvas, "SAMSUNG INDIA · GOOGLE STORE INDIA · CLAIMED FIGURES")
    bottom_bar(canvas, "BATTERY: SAMSUNG — 60W vs 45W  →")
    return canvas


def slide_5():
    canvas = make_bg(BLUE, 0.10)
    top_bar(canvas, 5)
    headline(canvas, "ONE THRONE.", "YOUR CALL.")
    subtitle(canvas, "THE VERDICT · SIX ROUNDS")

    px, py, pw, ph, pr = 64, 448, 952, 562, 30
    panel = rounded_fill(pw, ph, pr, PANEL)
    ImageDraw.Draw(panel).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=pr,
                                            outline=(38, 44, 54, 255), width=1)
    canvas.alpha_composite(panel, (px, py))

    draw_text(canvas, "THE SCORECARD", px + 32, py + 28, F(17, "SemiBold"), MUT, tracking=2.2)
    draw_text(canvas, "6 ROUNDS", px + pw - 32, py + 28, F(17, "Medium"), DIM, tracking=2.0, anchor="rt")

    rows = [
        ("CAMERA", "SAMSUNG", BLUE),
        ("DISPLAY", "PIXEL", CORAL),
        ("PERFORMANCE", "SAMSUNG", BLUE),
        ("BATTERY", "SAMSUNG", BLUE),
        ("SOFTWARE", "PIXEL", CORAL),
        ("DESIGN", "SAMSUNG", BLUE),
    ]
    row_h = 78
    start = py + 74
    for i, (cat, win, col) in enumerate(rows):
        ry = start + i * row_h
        draw_text(canvas, cat, px + 32, ry + row_h // 2, F(26, "Medium"), INK, tracking=0.8, anchor="lm")
        pill_w, pill_h = 170, 42
        pill_x = px + pw - 32 - pill_w
        pill_y = ry + (row_h - pill_h) // 2
        fill = blend(PANEL, col, 0.13)
        border = blend(PANEL, col, 0.52)
        p = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
        pd = ImageDraw.Draw(p)
        pd.rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=pill_h // 2,
                             fill=fill + (255,), outline=border + (255,), width=1)
        canvas.alpha_composite(p, (pill_x, pill_y))
        draw_text(canvas, win, pill_x + pill_w // 2, pill_y + pill_h // 2, F(17, "SemiBold"), col,
                  tracking=1.4, anchor="cm")
        if i < len(rows) - 1:
            ImageDraw.Draw(canvas).line([(px + 32, ry + row_h - 1), (px + pw - 32, ry + row_h - 1)],
                                        fill=(27, 32, 40), width=1)

    draw_text(canvas, "*ON PAPER — NO INDEPENDENT HEAD-TO-HEAD BENCHMARK FOR THESE TWO.",
              540, py + ph + 24, F(13, "Medium"), (82, 88, 98), tracking=1.0, anchor="ct")
    draw_text(canvas, "CROWN: SAMSUNG GALAXY S26 ULTRA", 540, 1098,
              F(31, "SemiBold"), BLUE, tracking=-0.3, anchor="ct")
    draw_text(canvas, "PIXEL TAKES DISPLAY + SOFTWARE  ·  COMMENT YOUR PICK",
              540, 1152, F(16, "Medium"), MUT, tracking=2.0, anchor="ct")
    bottom_bar(canvas, "SAVE THIS CAROUSEL  →")
    return canvas


SLIDES = [slide_1, slide_2, slide_3, slide_4, slide_5]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int, default=0, help="render one slide number (1-5)")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    picks = [args.only] if args.only else range(1, 6)
    for n in picks:
        canvas = SLIDES[n - 1]()
        path = os.path.join(OUT, f"slide-{n:02d}.png")
        canvas.convert("RGB").save(path, "PNG", optimize=True)
        print("saved", path, canvas.size)


if __name__ == "__main__":
    main()
