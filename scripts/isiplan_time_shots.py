"""Composes the Isiplan Time website images (1600 × 1000, the Isiplan page's look: dark blue gradient,
eyebrow + headline on the left, screens on the right) from the app's App Store screenshots.

    python3 scripts/isiplan_time_shots.py [path/to/IsiplanTime]
    python3 scripts/images.py           # then make the smaller copies

Also writes the app icon (assets/isiplan-time-icon-512/1024.png) from Brand/isiplan-time-mark-white-on-blue.png.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / 'Documents/GITHUB/IsiplanTime')
SHOTS = SRC / 'App/Store/Screenshots'
OUT = ROOT / 'assets/img'
W, H = 1600, 1000
FONT = '/System/Library/Fonts/SFNS.ttf'


def font(size, weight='Bold'):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def backdrop():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    navy, blue, purple = np.array([9, 14, 58]), np.array([28, 51, 218]), np.array([74, 32, 121])
    t = np.clip((x / W) * 0.75 + (y / H) * 0.25, 0, 1)[..., None]           # navy → blue, left to right
    img = navy * (1 - t) ** 1.4 + blue * (1 - (1 - t) ** 1.4)
    g = np.exp(-(((x - 0) / 700) ** 2 + ((y - H) / 450) ** 2))[..., None]     # purple glow, bottom left
    img = img * (1 - 0.8 * g) + purple * 0.8 * g
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')


def screen(path, width, radius):
    im = Image.open(path).convert('RGBA')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius, fill=255)
    im.putalpha(mask)
    return im


def place(canvas, im, x, y, radius):
    """Paste with a soft shadow and a thin light edge."""
    pad = 60
    sh = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 18, pad + im.width, pad + im.height + 18], radius, fill=(5, 8, 40, 150))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)), (x - pad, y - pad))
    canvas.alpha_composite(im, (x, y))
    ImageDraw.Draw(canvas).rounded_rectangle([x, y, x + im.width - 1, y + im.height - 1], radius,
                                             outline=(255, 255, 255, 70), width=2)


def headline(canvas, eyebrow, text, x=96, y=104):
    d = ImageDraw.Draw(canvas)
    d.text((x, y), eyebrow.upper(), font=font(22, 'Medium'), fill=(142, 155, 228))
    d.line([(x, y + 36), (x + 34, y + 36)], fill=(60, 110, 255), width=3)
    d.multiline_text((x, y + 62), text, font=font(76), fill='white', spacing=6)


def mac(name, width):
    return screen(SHOTS / 'mac' / name, width, round(width * 0.012))


def phone(name, width):
    return screen(SHOTS / 'iphone' / name, width, round(width * 0.11))


def watch(name, width):
    """A watch screenshot in a drawn case: dark aluminium case, Digital Crown and side button, band stubs."""
    scr = screen(SHOTS / 'watch' / name, width, round(width * 0.13))
    bez = round(width * 0.075)                      # black glass around the display
    case = round(width * 0.05)                      # metal rim
    cw, ch = scr.width + 2 * (bez + case), scr.height + 2 * (bez + case)
    band = round(ch * 0.2)
    crown = round(width * 0.06)
    im = Image.new('RGBA', (cw + crown, ch + 2 * band), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bw = round(cw * 0.74)
    for y0, y1 in ((0, band + 40), (band + ch - 40, ch + 2 * band)):             # band stubs
        d.rounded_rectangle([(cw - bw) // 2, y0, (cw + bw) // 2, y1], round(width * 0.06), fill=(24, 26, 38, 255))
    d.rounded_rectangle([cw - 6, band + round(ch * 0.22), cw + crown, band + round(ch * 0.38)], crown // 2,
                        fill=(70, 74, 88, 255))                                     # Digital Crown
    d.rounded_rectangle([cw - 6, band + round(ch * 0.50), cw + crown // 2, band + round(ch * 0.68)], crown // 3,
                        fill=(58, 62, 76, 255))                                     # side button
    d.rounded_rectangle([0, band, cw - 1, band + ch - 1], round(cw * 0.23), fill=(52, 56, 70, 255))
    d.rounded_rectangle([2, band + 2, cw - 3, band + ch - 3], round(cw * 0.225), outline=(120, 126, 150, 255), width=2)
    d.rounded_rectangle([case, band + case, cw - case - 1, band + ch - case - 1], round(cw * 0.19), fill=(0, 0, 0, 255))
    im.alpha_composite(scr, (case + bez, band + case + bez))
    return im


def place_free(canvas, im, x, y):
    """Paste a shaped object (no frame) with a soft shadow that follows its alpha."""
    pad = 60
    sh = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.getchannel('A').point(lambda v: 150 if v else 0)
    sh.paste((5, 8, 40, 255), (pad, pad + 18), a)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)), (x - pad, y - pad))
    canvas.alpha_composite(im, (x, y))


def save(canvas, name):
    canvas.convert('RGB').save(OUT / f'{name}.webp', quality=84, method=6)
    print('wrote', f'assets/img/{name}.webp')


def compose():
    # 1 hero: the Mac's Today, the iPhone in front on the left, Apple Watch in front on the right
    c = backdrop()
    m = mac('01-today.png', 1120)
    place(c, m, 300, 120, 14)
    p = phone('01-today.png', 290)
    place(c, p, 100, 1000 - p.height - 60, 32)
    w = watch('01-clock.png', 210)
    place_free(c, w, 1600 - w.width - 90, 1000 - w.height - 40)
    save(c, 'isiplan-time-1-hero')

    # 2 iPhone: Today, a day, Days
    c = backdrop()
    headline(c, 'On the go', 'Clock in\nin one tap.')
    for i, n in enumerate(['01-today.png', '03-day.png', '02-days.png']):
        p = phone(n, 300)
        place(c, p, 640 + i * 320, 90 if i != 1 else 150, 33)
    save(c, 'isiplan-time-2-iphone')

    # 3 Mac: Days
    c = backdrop()
    headline(c, 'Your days', 'Every hour\nin its place.')
    m = mac('02-days.png', 1000)
    place(c, m, 560, 330, 12)
    save(c, 'isiplan-time-3-mac-days')

    # 4 Reports: Mac reports with the iPhone month in front
    c = backdrop()
    headline(c, 'Reports', 'Signed off\neach month.')
    m = mac('03-reports.png', 1000)
    place(c, m, 560, 300, 12)
    p = phone('05-month.png', 240)
    place(c, p, 400, 1000 - p.height - 50, 27)
    save(c, 'isiplan-time-4-reports')

    # 5 iPhone: Reports and Settings
    c = backdrop()
    headline(c, 'Your rules', 'Overtime, holiday\nand the EU rules.')
    for i, n in enumerate(['04-reports.png', '06-settings.png']):
        p = phone(n, 300)
        place(c, p, 860 + i * 340, 90 if i == 0 else 150, 33)
    save(c, 'isiplan-time-5-iphone-rules')

    # 6 Apple Watch: Today, the day and Reports
    c = backdrop()
    headline(c, 'On your wrist', 'Clock in from\nApple Watch.')
    for i, n in enumerate(['01-clock.png', '02-day.png', '03-reports.png']):
        w = watch(n, 250)
        place_free(c, w, 600 + i * 330, (1000 - w.height) // 2 + (40 if i == 1 else -20))
    save(c, 'isiplan-time-6-watch')


def icon():
    mark = Image.open(SRC / 'Brand/isiplan-time-mark-white-on-blue.png').convert('RGBA')
    for s in (512, 1024):
        mark.resize((s, s), Image.LANCZOS).save(ROOT / f'assets/isiplan-time-icon-{s}.png', optimize=True)
        print('wrote', f'assets/isiplan-time-icon-{s}.png')


if __name__ == '__main__':
    compose()
    icon()
