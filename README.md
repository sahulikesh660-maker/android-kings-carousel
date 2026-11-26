# ANDROID KINGS — 5-slide carousel (1080×1350)

**Galaxy S26 Ultra vs Pixel 11 Pro XL.** A code-rendered, 4:5 Instagram/LinkedIn
carousel in the black editorial style of the reference: oversized Inter headline,
white product cards, electric-blue accent, quiet spec band, scorecard payoff.

**No AI image generation.** Every phone visual is an official product image from
Samsung India / the Google Store. The background cut-outs and all layout work are
done in Python/Pillow. Rendering runs in **GitHub Actions** — see
`.github/workflows/render.yml`.

## Slides

| # | Headline | Round |
| --- | --- | --- |
| 01 | TWO KINGS. ONE THRONE. | Cover |
| 02 | ZOOM. OR NOTHING. | Camera — 200MP vs 50MP |
| 03 | BIG. BRIGHT. BORDERLESS. | Display — 6.9″ vs 6.8″ |
| 04 | ALL DAY. ALL NIGHT. | Battery — 5,000 vs 5,115 mAh |
| 05 | ONE THRONE. YOUR CALL. | Verdict — Samsung 4–2 |

## Files

- `out/slide-01.png` … `out/slide-05.png` — final slides, 1080×1350 PNG
- `out/contact-sheet.png` — all five in one image
- `out/android-kings-carousel.pdf` — five-page PDF
- `out/android-kings-carousel.zip` — everything bundled
- `make_slides.py` — the renderer
- `prepare_assets.py` — product cut-out preparation

## Verified facts (official sources, 26 Nov 2026)

### Samsung Galaxy S26 Ultra — samsung.com/in
- 6.9″ (17.49 cm) Dynamic AMOLED 2X, QHD+ upscaling, 120 Hz, **2,600 nits** peak
- Privacy Display, S Pen, 7.9 mm, 214 g
- **200 MP** wide f/1.4, 50 MP ultra-wide f/1.9, **50 MP 5× tele** f/2.9, 10 MP 3× tele; 100× digital zoom
- Snapdragon 8 Elite Gen 5 for Galaxy
- **5,000 mAh**, **60 W** wired, 75% in ~30 min, 31 h video playback (Samsung claim)

### Google Pixel 11 Pro XL — store.google.com
- 6.8″ Super Actua, 120 Hz, up to **3,600 nits** peak, Gorilla Glass Victus 2, HiLight
- 8.5 mm, 226 g
- **50 MP** wide (1/1.3″), 48 MP ultra-wide, **48 MP tele**, 120× Pro Zoom, 42 MP front
- Google Tensor G6
- **5,115 mAh typical** (5,000 min), **45 W** wired, 75% in ~30 min, 30+ h battery life
- 7 years of OS and security updates

### Scorecard logic
Camera → Samsung (four rear lenses, dual optical tele). Display → Pixel (3,600 nits).
Performance → Samsung on paper (Snapdragon 8 Elite Gen 5 vs Tensor G6).
Battery → Samsung (60 W vs 45 W, 31 h video claim). Software → Pixel (7 years).
Design → Samsung (7.9 mm / 214 g vs 8.5 mm / 226 g). Final: **4–2 Samsung**.

> The two endurance numbers are claims from different vendors and different test
> methods — labelled as such on the slide. Performance is "on paper"; no
> independent head-to-head benchmark was used.

## Re-render locally

```bash
python3 prepare_assets.py
python3 make_slides.py
```

## Caption idea (Hinglish)

> TWO KINGS. ONE THRONE. 👑
> Galaxy S26 Ultra vs Pixel 11 Pro XL — 5 slides, 6 rounds.
> 200MP vs 50MP. 3,600 nits. 60W vs 45W. Final score: 4–2.
> Samsung ya Pixel? Comment your pick. 👇
