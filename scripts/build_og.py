"""Branded social share images (1200x630 JPG) for the three county sites and goldcountrylocal.com.

Facebook, LinkedIn, X and text-message previews read og:image from the server HTML and do not run
JavaScript, so every site points its og:image at one of these: site/og/<county>.jpg and site/og/gold-country.jpg.
Counts come from data/<county>/, so rerun monthly (the monthly workflow does).
"""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'scripts', 'fonts')
W, H = 1200, 630
GOLD = (240, 207, 134)
GOLD2 = (212, 162, 60)

COUNTIES = {
    'amador': {'name': 'Amador', 'domain': 'amadorlocal.com', 'night': (27, 12, 17), 'dom': (107, 23, 52), 'photo': 'suttercreek-main', 'focus': 0.55},
    'calaveras': {'name': 'Calaveras', 'domain': 'calaveraslocal.com', 'night': (14, 25, 19), 'dom': (47, 90, 60), 'photo': 'big-trees-3', 'focus': 0.5},
    'tuolumne': {'name': 'Tuolumne', 'domain': 'tuolumnelocal.com', 'night': (12, 22, 32), 'dom': (36, 80, 110), 'photo': 'columbia-stage-2', 'focus': 0.5},
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name + '.ttf'), size)


def cover(pid, focus=0.5):
    im = Image.open(os.path.join(ROOT, 'photos', pid + '-2000.webp')).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = int((im.height - H) * focus)
    return im.crop((x, y, x + W, y + H))


def shade(im, color, left=0.94, reach=0.78, bottom=0.55):
    """Darken the left side and the bottom with the county's night color so type stays readable."""
    ov = Image.new('RGBA', (W, H))
    px = ov.load()
    for xx in range(W):
        t = max(0.0, 1 - xx / (W * reach))
        a_left = left * (t ** 1.15)
        for yy in range(H):
            b = max(0.0, (yy / H - 0.45) / 0.55) * bottom
            a = min(1.0, a_left + b * (1 - a_left))
            px[xx, yy] = color + (int(a * 255),)
    out = im.convert('RGBA')
    out.alpha_composite(ov)
    return out


def tracked(d, xy, text, f, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + track
    return x


def wordmark(d, x, y, name):
    f = font('FrauncesItalic', 46)
    d.text((x, y), name, font=f, fill=(255, 255, 255))
    x2 = x + d.textlength(name, font=f) + 12
    d.ellipse((x2, y + 30, x2 + 9, y + 39), fill=GOLD2)
    x3 = x2 + 24
    d.line((x3, y + 16, x3, y + 44), fill=(255, 255, 255, 200), width=2)
    tracked(d, (x3 + 14, y + 21), 'LOCAL', font('InterSemi', 16), (255, 255, 255), 5)


def grain(im):
    noise = Image.effect_noise((W, H), 22).convert('L')
    n = Image.merge('RGBA', (noise, noise, noise, Image.new('L', (W, H), 14)))
    im.alpha_composite(n)
    return im


def county_card(key, c, stats):
    im = shade(cover(c['photo'], c['focus']), c['night'])
    d = ImageDraw.Draw(im)
    X = 72
    wordmark(d, X, 58, c['name'])
    d.text((X, 210), 'Everything local in', font=font('Fraunces', 62), fill=(255, 255, 255))
    d.text((X, 282), f"{c['name']} County", font=font('FrauncesItalic', 86), fill=GOLD)
    line = f"{stats['n']:,} businesses  ·  {stats['towns']} towns  ·  events daily"
    d.text((X, 410), line, font=font('Inter', 25), fill=(255, 255, 255, 225))
    d.line((X, 520, X + 46, 520), fill=GOLD2, width=3)
    tracked(d, (X + 62, 508), c['domain'].upper(), font('InterSemi', 18), (255, 255, 255), 3)
    return grain(im).convert('RGB')


def hub_card(st):
    im = shade(cover('sonora-pass-sunset', 0.55), (18, 13, 10), left=0.9, reach=0.85, bottom=0.6)
    d = ImageDraw.Draw(im)
    X = 72
    f = font('FrauncesItalic', 40)
    d.text((X, 58), 'Gold Country', font=f, fill=(255, 255, 255))
    x2 = X + d.textlength('Gold Country', font=f) + 10
    d.ellipse((x2, y := 58 + 26, x2 + 8, y + 8), fill=GOLD2)
    x3 = x2 + 22
    d.line((x3, 58 + 13, x3, 58 + 39), fill=(255, 255, 255), width=2)
    tracked(d, (x3 + 13, 58 + 17), 'LOCAL', font('InterSemi', 15), (255, 255, 255), 5)
    d.text((X, 190), 'The local guides to', font=font('FrauncesItalic', 40), fill=(255, 255, 255, 230))
    d.text((X, 236), 'Gold', font=font('Fraunces', 128), fill=(255, 255, 255))
    gx = X + d.textlength('Gold ', font=font('Fraunces', 128))
    d.text((gx, 236), 'Country', font=font('FrauncesItalic', 128), fill=GOLD)
    x = X
    for k in ('amador', 'calaveras', 'tuolumne'):
        c = COUNTIES[k]
        label = f"{c['name']} County"
        lf = font('InterSemi', 21)
        w = d.textlength(label, font=lf) + 62
        pill = Image.new('RGBA', (W, H))
        ImageDraw.Draw(pill).rounded_rectangle((x, 430, x + w, 476), radius=23, fill=(12, 9, 7, 150), outline=(255, 255, 255, 110), width=1)
        im.alpha_composite(pill)
        d = ImageDraw.Draw(im)
        d.ellipse((x + 9, 439, x + 37, 467), fill=c['dom'])
        d.text((x + 17, 440), c['name'][0], font=font('FrauncesItalic', 21), fill=(255, 255, 255))
        d.text((x + 48, 441), label, font=lf, fill=(255, 255, 255))
        x += w + 12
    total = sum(s['n'] for s in st.values())
    d.line((X, 540, X + 46, 540), fill=GOLD2, width=3)
    tracked(d, (X + 62, 528), f"GOLDCOUNTRYLOCAL.COM  ·  {total:,} LOCAL BUSINESSES", font('InterSemi', 17), (255, 255, 255), 2.5)
    return grain(im).convert('RGB')


def main():
    out = os.path.join(ROOT, 'site', 'og')
    os.makedirs(out, exist_ok=True)
    st = {}
    for k in COUNTIES:
        biz = json.load(open(os.path.join(ROOT, 'data', k, 'businesses.json')))
        st[k] = {'n': len(biz), 'towns': len({r['town'] for r in biz if r['town'] != 'Countywide'})}
        county_card(k, COUNTIES[k], st[k]).save(os.path.join(out, k + '.jpg'), quality=86, optimize=True, progressive=True)
    hub_card(st).save(os.path.join(out, 'gold-country.jpg'), quality=86, optimize=True, progressive=True)
    print('share images built', st)


if __name__ == '__main__':
    main()
