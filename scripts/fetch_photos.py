"""Download the Wikimedia Commons photos listed in photos/photos.json as optimized WebP (2000px and 900px wide)
and write photos/credits.json. Run by the 'Fetch photos' GitHub Action (the photos stay credited on each site)."""
import json, os, io, time, requests
from urllib.parse import quote
from PIL import Image
S = requests.Session(); S.headers['User-Agent'] = 'GoldCountryDirectory/1.0 (https://github.com/codeitwatson/gold-country-directory; mindy@coremapbuilds.com)'
items = json.load(open('photos/photos.json'))
credits = {}
for pid, title, artist, lic in items:
    name = title[5:]
    credits[pid] = {'title': name, 'artist': artist, 'license': lic, 'source': 'https://commons.wikimedia.org/wiki/' + quote(title.replace(' ', '_'))}
    if os.path.exists(f'photos/{pid}-900.webp') and os.path.exists(f'photos/{pid}-2000.webp'): continue
    url = 'https://commons.wikimedia.org/w/index.php?title=Special:FilePath/' + quote(name.replace(' ', '_')) + '&width=2400'
    for a in range(4):
        r = S.get(url, timeout=90)
        if r.ok and r.headers.get('content-type', '').startswith('image'): break
        time.sleep(5 * (a + 1))
    if not r.ok: print('FAIL', pid, r.status_code); continue
    im = Image.open(io.BytesIO(r.content)).convert('RGB')
    for w, q in [(2000, 72), (900, 70)]:
        c = im.copy(); c.thumbnail((w, w * 2), Image.LANCZOS)
        c.save(f'photos/{pid}-{w}.webp', 'WEBP', quality=q, method=6)
    print('ok', pid, im.size)
    time.sleep(1)
json.dump(credits, open('photos/credits.json', 'w'), ensure_ascii=False, indent=1)
