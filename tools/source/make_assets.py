#!/usr/bin/env python3
"""Generate responsive WebP variants, 1200x630 Open Graph JPEGs and the site logo.

Run before tools/source/build.py:
    python tools/source/make_assets.py
    python tools/source/build.py
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cities import cities  # noqa: E402
from hubs import hubs  # noqa: E402
from models import models  # noqa: E402

IMG_DIR = ROOT / 'assets' / 'img'
OG_DIR = ROOT / 'assets' / 'og'
VARIANT_WIDTHS = (480, 800, 1200)
FONT_BOLD = r'C:\Windows\Fonts\segoeuib.ttf'
FONT_REG = r'C:\Windows\Fonts\segoeui.ttf'
FONT_SEMI = r'C:\Windows\Fonts\seguisb.ttf'
RED = '#c51224'
INK = '#f4f6f9'
MUTED = '#a9bad0'
SUB = '#dbe4f0'


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, text, path, max_size, max_width, min_size=34):
    size = max_size
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, min_size)


def slug(page):
    return page.strip('/').replace('/', '-') or 'home'


def make_variants():
    count = 0
    for key in models:
        src = IMG_DIR / f'{key}.webp'
        if not src.exists():
            raise SystemExit(f'Missing source image: {src}')
        with Image.open(src) as im:
            im = im.convert('RGB')
            for width in VARIANT_WIDTHS:
                if width >= im.width:
                    continue
                height = round(im.height * width / im.width)
                out = IMG_DIR / f'{key}-{width}.webp'
                im.resize((width, height), Image.Resampling.LANCZOS).save(out, 'WEBP', quality=80, method=6)
                count += 1
                print(f'variant {out.name}: {width}x{height} ({out.stat().st_size / 1024:.1f} KB)')
    return count


def make_logo():
    size = 512
    logo = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=112, fill=RED)
    f = font(FONT_BOLD, 224)
    d.text((size / 2, size / 2 - 6), 'MY', font=f, fill='#ffffff', anchor='mm')
    out = ROOT / 'assets' / 'logo.png'
    logo.save(out, 'PNG', optimize=True)
    print(f'logo {out.name}: {out.stat().st_size / 1024:.1f} KB')


def specs():
    custom = {
        '': ('Dealer Motor Honda', 'Soloraya', 'Cash & Kredit • Mas Yusuf', 'SALES MOTOR HONDA • SOLO RAYA'),
        'wilayah/': ('Area Penjualan', 'Motor Honda', '7 Wilayah Solo Raya • Dealer Cemani', 'AREA LAYANAN • SOLO RAYA'),
        'motor-honda/': ('Katalog Motor', 'Honda Soloraya', '7 Model • Harga OTR, Cash & Kredit', 'PILIHAN MODEL • SOLO RAYA'),
        'pembelian-cash/': ('Beli Motor Honda', 'Cash di Soloraya', 'Panduan Model, Harga OTR & Serah Terima', 'PEMBELIAN CASH • SOLO RAYA'),
        'kredit-motor-honda/': ('Kredit Motor Honda', 'Soloraya', 'DP, Cicilan, Tenor & Persyaratan', 'KONSULTASI KREDIT • SOLO RAYA'),
        'lokasi-dealer/': ('Dealer Honda', 'Cemani, Grogol', 'Sukoharjo • Senin–Minggu 08.00–17.00 WIB', 'LOKASI SHOWROOM • SUKOHARJO'),
    }
    result = []
    for key, data in hubs.items():
        page = key + '/' if key else ''
        title1, title2, sub, eyebrow = custom[page]
        result.append(dict(page=page, image=data['image'], t1=title1, t2=title2, sub=sub, eye=eyebrow))
    for key, data in cities.items():
        result.append(dict(page=f'wilayah/{key}/', image=data['image'], t1='Motor Honda', t2=data['short'],
                           sub='Layanan Cash & Kredit • Mas Yusuf', eye='AREA LAYANAN • SOLO RAYA'))
    for key, data in models.items():
        result.append(dict(page=f'motor-honda/{key}/', image=key, t1=data['name'], t2='di Soloraya',
                           sub='Harga OTR • Cash & Kredit • Mas Yusuf', eye='MOTOR HONDA BARU • SOLO RAYA'))
    return result


def gradient_background():
    bg = Image.new('RGB', (1200, 630))
    top, bottom = (13, 23, 38), (23, 42, 69)
    px = bg.load()
    for y in range(630):
        t = y / 629
        color = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(1200):
            px[x, y] = color
    # Soft red accent glow in the upper right behind the product panel.
    glow = Image.new('RGBA', (1200, 630), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((820, -260, 1500, 360), fill=(197, 18, 36, 95))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.alpha_composite(bg.convert('RGBA'), glow)
    # Subtle darker vignette bottom left for text legibility.
    shade = Image.new('RGBA', (1200, 630), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle((0, 0, 740, 630), fill=(8, 15, 26, 55))
    return bg


BACKGROUND = gradient_background()


def product_panel(im):
    canvas = BACKGROUND.copy()
    d = ImageDraw.Draw(canvas)
    # Shadow under the white card.
    shadow = Image.new('RGBA', (1200, 630), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((744, 152, 1144, 506), radius=32, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    canvas = Image.alpha_composite(canvas, shadow)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((738, 138, 1138, 492), radius=32, fill='#f7f7f4')
    # Product photo on a white background, contained inside the panel.
    photo = im.convert('RGBA')
    white = Image.new('RGBA', photo.size, (255, 255, 255, 255))
    photo = Image.alpha_composite(white, photo).convert('RGB')
    box_w, box_h = 330, 248
    scale = min(box_w / photo.width, box_h / photo.height)
    new_size = (round(photo.width * scale), round(photo.height * scale))
    photo = photo.resize(new_size, Image.Resampling.LANCZOS)
    x = 938 - new_size[0] // 2
    y = 292 - new_size[1] // 2
    canvas.paste(photo, (x, y))
    d = ImageDraw.Draw(canvas)
    d.text((938, 458), 'Foto referensi', font=font(FONT_REG, 17), fill='#6b7280', anchor='mm')
    return canvas


def make_og(items):
    og_dir = OG_DIR
    og_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for item in items:
        page = item['page']
        img_key = item['image']
        with Image.open(IMG_DIR / f'{img_key}.webp') as src:
            canvas = product_panel(src)
        d = ImageDraw.Draw(canvas)

        # Brand lockup.
        d.rounded_rectangle((64, 54, 122, 112), radius=13, fill=RED)
        d.text((93, 84), 'MY', font=font(FONT_BOLD, 26), fill='#ffffff', anchor='mm')
        d.text((138, 56), 'MAS YUSUF', font=font(FONT_BOLD, 27), fill='#ffffff')
        d.text((138, 95), 'SALES MOTOR HONDA SOLORAYA', font=font(FONT_SEMI, 13), fill='#9fb2c8')

        # Eyebrow + title.
        d.text((64, 150), item['eye'], font=font(FONT_BOLD, 17), fill='#ff8f98')
        f1 = fit_font(d, item['t1'], FONT_BOLD, 72, 622, 40)
        d.text((60, 184), item['t1'], font=f1, fill='#ffffff')
        f2 = fit_font(d, item['t2'], FONT_BOLD, 72, 622, 40)
        d.text((60, 268), item['t2'], font=f2, fill='#ff5560')

        # Subtitle.
        fs = fit_font(d, item['sub'], FONT_REG, 28, 622, 22)
        d.text((64, 368), item['sub'], font=fs, fill=SUB)

        # WhatsApp pill.
        pill_text = 'WhatsApp 0813-9354-7004'
        fp = font(FONT_BOLD, 25)
        pill_w = d.textlength(pill_text, font=fp) + 54
        d.rounded_rectangle((64, 428, 64 + pill_w, 486), radius=16, fill=RED)
        d.text((64 + pill_w / 2, 456), pill_text, font=fp, fill='#ffffff', anchor='mm')

        # Footer area line.
        d.line((64, 540, 1136, 540), fill='#2b3e58', width=2)
        d.text((64, 560), 'Solo · Klaten · Sragen · Karanganyar · Sukoharjo · Wonogiri · Boyolali',
               font=font(FONT_REG, 19), fill=MUTED)

        out = og_dir / f'{slug(page)}.jpg'
        canvas.convert('RGB').save(out, 'JPEG', quality=85, optimize=True, progressive=True)
        total += out.stat().st_size
        print(f'og {out.name}: {out.stat().st_size / 1024:.1f} KB')
    return total


def main():
    variants = make_variants()
    items = specs()
    make_logo()
    total = make_og(items)
    print(f'Done: {variants} responsive variants, {len(items)} OG images ({total / 1024:.0f} KB total)')


if __name__ == '__main__':
    main()
