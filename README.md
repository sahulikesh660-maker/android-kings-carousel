# ANDROID KINGS — 5-slide carousel (1080×1350)

**Galaxy S26 Ultra vs Pixel 11 Pro XL.** Code-rendered with Pillow in the exact
reference grammar: dark textured canvas, small blue kicker pill, Inter headline,
compact white product cards (two devices each), dark spec cards, wide blue
footer, and quiet source line. Lots of deliberate negative space.

**No AI image generation.** Every phone visual is an official product image from
Samsung India / the Google Store. Background cut-outs are flat-colour flood fills.
Rendering runs in **GitHub Actions** — see `.github/workflows/render.yml`.

## Slides

| # | Headline | Round |
| --- | --- | --- |
| 01 | TWO KINGS. ONE THRONE. | Cover |
| 02 | MEGAPIXELS? OR MAGIC? | Camera — 200MP vs 50MP |
| 03 | BUILT TO DOMINATE. | Performance — 8 Elite vs Tensor G6 |
| 04 | POWER. WITHOUT LIMITS. | Battery — 5,000 vs 5,115 mAh |
| 05 | TWO PHILOSOPHIES. ONE CHOICE. | Verdict |

## Files

- `out/slide-01.png` … `out/slide-05.png` — final slides, 1080×1350 PNG
- `out/contact-sheet.png` — all five in one image
- `out/android-kings-carousel.pdf` — five-page PDF
- `out/android-kings-carousel.zip` — everything bundled
- `make_slides.py` — the reference-style renderer
- `prepare_assets.py` — product cut-out preparation

## Verified facts (official sources, 26 Nov 2026)

- **Camera:** S26 Ultra — 200 MP wide f/1.4, 50 MP ultra-wide, 50 MP 5× tele,
  10 MP 3× tele, 100× digital. Pixel 11 Pro XL — 50 MP wide (1/1.3″), 48 MP
  ultra-wide, 48 MP tele, 120× Pro Zoom.
- **Performance:** Snapdragon 8 Elite Gen 5 for Galaxy vs Google Tensor G6.
  No independent head-to-head benchmark — labelled "REAL-WORLD TEST" on the slide.
- **Battery:** 5,000 mAh / 60 W / 31 h video claim vs 5,115 mAh typical / 45 W /
  30+ h claim. Both figures are manufacturer-rated and labelled as such.
- **Extras:** S Pen built into the Galaxy; Pixel offers 7 years of OS and
  security updates.

## Re-render locally

```bash
python3 prepare_assets.py
python3 make_slides.py
```

## Caption idea (Hinglish)

> TWO KINGS. ONE THRONE. 👑
> Galaxy S26 Ultra vs Pixel 11 Pro XL — 5 slides, 4 rounds.
> 200MP vs 50MP. Snapdragon vs Tensor. 60W vs 45W.
> Two philosophies. One choice. Comment your pick. 👇
