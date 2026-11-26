#!/usr/bin/env python3
"""
ANDROID KINGS — 5-slide 4:5 carousel (1080x1350)
Style-sampled from the reference: dark textured canvas, small blue kicker pill,
Inter headline, compact white product cards, dark spec cards, wide blue footer.
Galaxy S26 Ultra vs Pixel 11 Pro XL. Official imagery only; no AI generation.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "out")
FONT_PATH = os.path.join(ASSETS, "Inter.ttf")

W, H = 1080, 1350
X, RX = 64, 1016

WHITE = (243, 246, 250)
GREY = (142, 152, 166)
DIM = (103, 112, 128)
BLUE = (58, 155, 255)
CARD = (17, 21, 28)
BORDER = (35, 43, 55)
PANEL = (245, 246, 248)
NAVY = (19, 38, 62)
PILL = (24, 52, 88)

WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}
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


def round_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def make_bg():
    fw, fh = 270, 480
    yy = np.linspace(0, 1, fh)[:, None, None]
    arr = np.array((11, 12, 16), np.float32)[None, None, :] * (1 - yy) + \
        np.array((6, 7, 10), np.float32)[None, None, :] * yy
    arr = np.repeat(arr, fw, axis=1)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize(
        (W, H), Image.Resampling.BILINEAR)

    rng = np.random.default_rng(20261126)
    a = rng.integers(0, 12, (fw, fh), dtype=np.uint8)
    a = Image.fromarray(a, "L").resize((W, H), Image.Resampling.BILINEAR)
    aa = np.asarray(a, np.uint8)
    grain = Image.fromarray(np.dstack([
        np.full_like(aa, 220), np.full_like(aa, 230),
        np.full_like(aa, 240), aa]), "RGBA")
    return Image.alpha_composite(img.convert("RGBA"), grain).convert("RGBA")


def pill(canvas, text, y=72):
    f = F(24, "Medium")
    tw = text_width(text, f, 1.0)
    w = int(tw + 36)
    layer = Image.new("RGBA", (w, 48), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([0, 0, w - 1, 47], radius=24, fill=PILL + (255,))
    canvas.alpha_composite(layer, (X, y))
    draw_text(canvas, text, X + 18, y + 12, f, WHITE, tracking=1.0)


def counter(canvas, idx, y=72):
    draw_text(canvas, f"{idx:02d} / 05", RX, y, F(26, "Regular"), GREY, tracking=0.5, anchor="rt")


def headline(canvas, line1, line2):
    draw_text(canvas, line1, X, 150, F(80, "Regular"), WHITE, tracking=-1.0)
    draw_text(canvas, line2, X, 245, F(80, "Light"), BLUE, tracking=-1.0)


def kicker(canvas, text):
    draw_text(canvas, text, X, 350, F(27, "Regular"), GREY, tracking=0.3)


def white_card(canvas, name, x, y=455, w=466, h=300):
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=PANEL + (255,))
    im = Image.open(os.path.join(ASSETS, name)).convert("RGBA")
    max_h = h - 28
    r = min((w - 26) / im.width, max_h / im.height)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.Resampling.LANCZOS)
    card.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    canvas.alpha_composite(card, (x, y))


def white_card_pair(canvas, n1, n2, x, y=455, w=466, h=300):
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=PANEL + (255,))
    target_h = h - 28
    ims = []
    for n in (n1, n2):
        im = load(n)
        r = target_h / im.height
        ims.append(im.resize((max(1, round(im.width * r)), target_h), Image.Resampling.LANCZOS))
    total = sum(i.width for i in ims) + 18
    if total > w - 30:
        k = (w - 30) / total
        ims = [i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.Resampling.LANCZOS) for i in ims]
        total = sum(i.width for i in ims) + 18
    px = (w - total) // 2
    for im in ims:
        card.alpha_composite(im, (px, (h - im.height) // 2))
        px += im.width + 18
    canvas.alpha_composite(card, (x, y))


def names(canvas, left, right, left_sub, right_sub):
    draw_text(canvas, left, X, 780, F(29, "Medium"), WHITE)
    draw_text(canvas, right, 550, 780, F(29, "Medium"), WHITE)
    draw_text(canvas, left_sub, X, 820, F(24, "Regular"), GREY)
    draw_text(canvas, right_sub, 550, 820, F(24, "Regular"), GREY)


def banner(canvas, name, y=430, h=150):
    im = Image.open(os.path.join(ASSETS, name)).convert("RGB")
    r = max(W / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.Resampling.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - h) // 2,
                  (im.width - W) // 2 + W, (im.height - h) // 2 + h))
    im = im.convert("RGBA")
    mask = round_mask(W, h, 28)
    # dark bottom shade, same grammar as the reference
    sh = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for i in range(48):
        sd.line([(0, h - 48 + i), (W, h - 48 + i)], fill=(4, 6, 10, int(140 * i / 48)))
    sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", (W, h), 0), mask))
    im = Image.alpha_composite(im, sh)
    layer = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    layer.paste(im, (0, 0), mask)
    canvas.alpha_composite(layer, (X, y))


def spec_card(canvas, x, brand, big, s1, s2, y=600, w=466, h=210):
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=30, fill=CARD + (255,),
                        outline=BORDER + (255,), width=2)
    canvas.alpha_composite(card, (x, y))
    draw_text(canvas, brand, x + 28, y + 26, F(27, "Regular"), GREY)
    size = 78
    while size > 44 and text_width(big, F(size, "Regular")) > w - 60:
        size -= 2
    draw_text(canvas, big, x + 28, y + 74, F(size, "Regular"), WHITE)
    draw_text(canvas, s1, x + 28, y + 142, F(27, "Medium"), BLUE)
    draw_text(canvas, s2, x + 28, y + 178, F(24, "Regular"), GREY)


def section(canvas, title, bullets):
    draw_text(canvas, title, X, 830, F(36, "Regular"), WHITE)
    for i, (head, line) in enumerate(bullets):
        yy = 900 + i * 55
        hf = F(26, "Medium")
        hw = text_width(head, hf)
        draw_text(canvas, head, X, yy, hf, WHITE)
        draw_text(canvas, line, X + hw + 22, yy, F(26, "Regular"), GREY)


def center_line(canvas, text, y=1040):
    draw_text(canvas, text, 540, y, F(28, "Regular"), GREY, tracking=0.8, anchor="ct")


def footer(canvas, text):
    x, y, w, h = 40, 1188, 1000, 90
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle([0, 0, w - 1, h - 1], radius=32, fill=NAVY + (255,))
    canvas.alpha_composite(layer, (x, y))
    size = 32
    f = F(size, "Medium")
    tw = text_width(text, f, 1.0)
    if tw > w - 60:
        size = max(20, int(size * (w - 60) / tw))
        f = F(size, "Medium")
    draw_text(canvas, text, 540, y + h // 2, f, WHITE, tracking=1.0, anchor="cm")


def source(canvas, text):
    draw_text(canvas, text, 540, 1302, F(21, "Regular"), DIM, tracking=0.5, anchor="ct")


def load(name):
    return Image.open(os.path.join(ASSETS, name)).convert("RGBA")


# ---------------------------------------------------------------- slides
def slide_1():
    c = make_bg()
    pill(c, "THE ULTIMATE ANDROID SHOWDOWN")
    counter(c, 1)
    headline(c, "TWO KINGS.", "ONE THRONE.")
    kicker(c, "ONE THRONE. TWO CONTENDERS.")
    white_card(c, "s26_trio.png", X)
    white_card(c, "pixel_pair.png", 550)
    names(c, "GALAXY S26", "PIXEL 11 PRO", "ULTRA", "XL")
    center_line(c, "ONE TITLE. TWO CONTENDERS.")
    footer(c, "TWO WORLDS. ONE DECISION.")
    source(c, "OFFICIAL PRODUCT IMAGERY · SAMSUNG / GOOGLE")
    return c


def slide_2():
    c = make_bg()
    pill(c, "01 — CAMERA")
    counter(c, 2)
    headline(c, "MEGAPIXELS?", "OR MAGIC?")
    kicker(c, "200MP vs 50MP. BOTH 5x OPTICAL. THEN WHAT CHANGES?")
    banner(c, "banner_camera.jpg")
    spec_card(c, X, "SAMSUNG", "200MP", "Galaxy Wide Camera", "5x + 3x optical")
    spec_card(c, 550, "GOOGLE", "50MP", "Pixel Wide Camera", "5x tele · 120x Pro Zoom")
    section(c, "THE REAL CAMERA TEST", [
        ("LOW LIGHT", "kaun si photo zyada natural?"),
        ("ZOOM TEST", "door ki cheez kaun behtar dikhaaye?"),
    ])
    center_line(c, "REAL PHOTOS, NOT JUST SPECS.")
    footer(c, "MEGAPIXELS ≠ REAL-WORLD CAMERA WINNER")
    source(c, "CAMERA SPECS · OFFICIAL SOURCES · NO SAMPLE CLAIMS")
    return c


def slide_3():
    c = make_bg()
    pill(c, "02 — PERFORMANCE")
    counter(c, 3)
    headline(c, "BUILT TO", "DOMINATE.")
    kicker(c, "BOTH FLAGSHIPS. DIFFERENT PHILOSOPHIES.")
    banner(c, "banner_chip.jpg")
    spec_card(c, X, "SAMSUNG", "8 Elite", "Snapdragon", "NPU · CPU · GPU")
    spec_card(c, 550, "GOOGLE", "G6", "Google Tensor", "AI-first · vapor chamber")
    section(c, "NOT JUST BENCHMARKS.", [
        ("GAMING FPS", "kaun lambe samay tak tez?"),
        ("AI PROCESSING", "kaun rozmarra mein smart?"),
    ])
    center_line(c, "SUSTAINED > PEAK.")
    footer(c, "REAL-WORLD TEST")
    source(c, "NO INDEPENDENT HEAD-TO-HEAD BENCHMARK")
    return c


def slide_4():
    c = make_bg()
    pill(c, "03 — BATTERY & EXTRAS")
    counter(c, 4)
    headline(c, "POWER.", "WITHOUT LIMITS.")
    kicker(c, "BIG CELL. FAST CHARGE. DIFFERENT CLAIMS.")
    banner(c, "banner_battery.jpg")
    spec_card(c, X, "SAMSUNG", "5,000", "mAh battery", "60W · 75% in ~30 min")
    spec_card(c, 550, "GOOGLE", "5,115", "mAh typical", "45W · 75% in ~30 min")
    section(c, "THE EXTRAS", [
        ("S PEN", "Samsung: built in - shoot aur edit"),
        ("7 YEARS", "Pixel: OS + security updates"),
    ])
    center_line(c, "RATED CLAIMS · REAL-WORLD USAGE VARIES.")
    footer(c, "*MANUFACTURER RATED · CONDITIONS VARY")
    source(c, "BATTERY CLAIMS · MANUFACTURER DATA")
    return c


def slide_5():
    c = make_bg()
    pill(c, "04 — THE CHOICE")
    counter(c, 5)
    headline(c, "TWO PHILOSOPHIES.", "ONE CHOICE.")
    kicker(c, "SIX ROUNDS. ONE CROWN.")
    white_card_pair(c, "s26_front.png", "s26_silver.png", X)
    white_card_pair(c, "pixel_front.png", "pixel_back.png", 550)
    names(c, "GALAXY S26 ULTRA", "PIXEL 11 PRO XL", "VIDEO · S PEN · SPEED", "DISPLAY · AI · 7 YEARS")
    center_line(c, "YOUR WINNER?")
    footer(c, "COMMENT YOUR PICK  →")
    source(c, "FLAGSHIP SHOWDOWN · EP 02")
    return c


SLIDES = [slide_1, slide_2, slide_3, slide_4, slide_5]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int, default=0)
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
